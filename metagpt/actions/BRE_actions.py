from metagpt.actions import Action
from metagpt.roles import Role
from metagpt.schema import Message
from metagpt.logs import logger
import tiktoken
from metagpt.actions.BRE_utilities import  BRE_util
import re
from metagpt.const import DEFAULT_WORKSPACE_ROOT
import os
 
# ssl error in tiktoken 
#  D:\metagpt-planner\.venv\Lib\site-packages\tiktoken\load.py
#  change the line 25 by adding verify = false in the requests.get() function



def get_tokens(code:str):
    encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
    token = encoding.encode(code)
    return len(token)

class RepositoryCodeParser_Action(Action):
    """This Action will accessing, parsing raw business data and extract the code from it"""
 
    name : str = "RepositoryCodeParser"
 
    async def run(self, path: str):
        logger.info("---At Repository Code Parser Action---")
        context = BRE_util()
        # Target_directory =  os.path.join(DEFAULT_WORKSPACE_ROOT,"MetaGPT")
        folder_path = os.path.join(DEFAULT_WORKSPACE_ROOT, context.folder_name)
        folder_path = os.path.join(folder_path, "input")
        logger.debug(f"checking cobol files from Folder path: {folder_path}")        

        # file_path = context.file # Path to the file containing the code

        for root, dirs, files in os.walk(folder_path):
            for file in files:
                if file.endswith(".cob") or file.endswith(".cbl"):
                    logger.debug(f"Found cobol file: {file}")
                    filename= file
                    file_path = os.path.join(root, file)


                    with open(file_path, 'r') as file:
                        # Read the content of the file
                        text = file.read()

                    context.code.append([filename,text])
        logger.info(f"--- code parsed---{context.code}")
        return "REPOSITORY CODE PARSER RETURNING CODE"
 
class TokenCalculator(Action):
    """This Action will calculate the total number tokens and return token count"""
 
    name : str = "TokenCalculator"
 
    async def run(self, his: str):
        logger.info("---At TokenCalculator Action---")
        context = BRE_util()    
        maxTokens=0    
 
        for file,text in context.code:
            token_count = get_tokens(text)
            maxTokens = max(maxTokens,token_count)
            logger.info(f"Calculated token size for {file=} is {token_count}")
           

        context.token_count = maxTokens
        if maxTokens < context.tokenThreshold_value:
            context.chunks = context.code
            return f"Total Maximum TOKEN is {maxTokens} and threshold value is {context.threshold_value} since it is within the threshold value so we don't need to perform any chunking action."
        return f"Total TOKEN is {maxTokens} and threshold value is {context.threshold_value} so it is exceeding the threshold value"
   
class LogicalChunking(Action):
    """This Action will segments and organizes the parsed code into logical, meaningful chunks"""
 
    name : str = "LogicalChunking"
 
    async def run(self, his: str):
        logger.info("---At LogicalChunking Action---")
        context = BRE_util()
        if context.token_count == -1:
            logger.log("Total Token count is not calculated yet")
            return "Total Token count is not calculated yet"
        
        if context.token_count < context.threshold_value:
            logger.info("Token count is within the threshold value, no need to perform chunking")
            context.chunks=[context.code]
            return "Token count is within the threshold value, no need to perform chunking"
        # Regex patterns to identify COBOL divisions and sections
        patterns = {
            "IDENTIFICATION": re.compile(r"IDENTIFICATION DIVISION\..*?(?=ENVIRONMENT DIVISION\.|DATA DIVISION\.|SCREEN DIVISION\.|PROCEDURE DIVISION\.|\Z)", re.DOTALL | re.IGNORECASE),
            "ENVIRONMENT": re.compile(r"ENVIRONMENT DIVISION\..*?(?=DATA DIVISION\.|SCREEN DIVISION\.|PROCEDURE DIVISION\.|\Z)", re.DOTALL | re.IGNORECASE),
            "DATA": re.compile(r"DATA DIVISION\..*?(?=SCREEN DIVISION\.|PROCEDURE DIVISION\.|\Z)", re.DOTALL | re.IGNORECASE),
            "SCREEN": re.compile(r"SCREEN DIVISION\..*?(?=PROCEDURE DIVISION\.|\Z)", re.DOTALL | re.IGNORECASE),
            "PROCEDURE": re.compile(r"PROCEDURE DIVISION\..*", re.DOTALL | re.IGNORECASE),
        }
        context=BRE_util()
        
        token_limit = context.threshold_value

        for file, cobol_code in context.code:
        # List to store chunks
            chunks = []
            current_chunk = ""
            total_tokens = 0

            # Helper function to add a chunk and reset current chunk
            def add_chunk(chunk_code):
                nonlocal current_chunk, total_tokens
                chunk_tokens = get_tokens(chunk_code)
                if total_tokens + chunk_tokens > token_limit:
                    # If the current chunk exceeds the limit, finalize the chunk
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = chunk_code  # Start a new chunk
                    total_tokens = chunk_tokens
                else:
                    current_chunk += "\n" + chunk_code  # Append to current chunk
                    total_tokens += chunk_tokens
    
            # Start chunking the code by matching each division/section using the patterns
            for section, pattern in patterns.items():
                matches = pattern.findall(cobol_code)

                # Print debug information about what matches are found
                # print(f"Matches for {section}: {matches}")  # Debugging line

                for match in matches:
                    add_chunk(match.strip())

            # Add any remaining chunk (in case it wasn’t added yet)
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            logger.info(f" {len(chunks)} chunks are created for {file=}\n")
            context.chunks.append([file,chunks])

        return "LOGICAL CHUNKING are successfully created"
   
class BRE_Generator_Action(Action):
 
    name: str = "BRE_Generator"
    desc: str = "This action will extract business requirements from the provided code"
 
    async def run(self, history: str):
        # , code: str
        context = BRE_util()
        logger.info("---At BRE Generator Action---")
        for file,chunks in context.chunks:
            for chunk in chunks:
                prompt = context.BRE_Generator_PROMPT_TEMPLATE.format(code=chunk)
                rsp = await self._aask(prompt)
                logger.info(f"Business Logic Extracted {rsp}")
                context.BRE[file].append(rsp)

        return "Business Logic Extracted. Now we need to evaluate the business logic"
   
class BRE_Reviewer_Action(Action):
    # PROMPT_TEMPLATE: str = """You are a business requirement evaluation expert, Now analyze the below provided cobol code and business requirements of that respective cobol code,
    # And evaluate by grading the business requirements to the cobol code.
    # Only provide the grades on a scale of 1 to 10, DO NOT HALUCINATE.
    # code: {code},
    # BRE: {BRE},
    # Return: Only Return the overall grade in the first line following example format and explanation in the next line if score is less
    # example: "8"
    # provide feedback here
    # """
    PROMPT_TEMPLATE: str = """You are a business requirement evaluation expert, 
    Validate the following extracted business rules against the provided COBOL code snippet. Assess the accuracy, completeness, and clarity of the business rules description.
    Provide a numerical correctness score (0-100) indicating the overall correctness of the extracted business rules. 
    Additionally, offer brief suggestions for enhancing the business rules's accuracy, clarity, or completeness from code only. \n  DO NOT HALUCINATE.
    code: {code},
    Extracted Business rules: {BRE},
    Return: Only Return the overall accurate grade in the first line following indicating the overall correctness of the extracted business rules from code and Brief suggestions for enhancing the business rules's in next line.
    example:
    82 (should be between 0-100)
    Provide specific suggestions for enhancing the alignment between business rules and code. Please ensure your feedback is detailed and directly related to the code and business rules, Mention it in points
    Note : feedback should not be generic. It should be specific to the code and business rules only amd clearly highlight loop part, conditional statements, data manipulation, variable declaration and defination, variable type etc.
    Constraint: Analyze and evaluate the business rules strictly based on the code provided. Only include rules directly inferred from the code and avoid making assumptions. For instance, if the code specifies that an input type is a string, the corresponding business rule should state that the input must be of type string. Do not introduce additional validations or rules that are not explicitly mentioned in the code itself. Ensure that no external information or context influences the evaluation.
   """
   
    name: str = "BRE_Reviewer"
    # temp: int=1

    desc : str = "This action will evaluate the business requirements and cobol code"
 
    async def run(self,history: str):
        # code: str
        # BRE: str
        logger.info("---At BRE Evaluator Action---")  #FEEDBACK
        # prompt = self.PROMPT_TEMPLATE.format(code=code, BRE=BRE)
        # rsp = await self._aask(prompt)
        context = BRE_util()
        if len(context.BRE)==0:
            logger.info("Inside BRE_Evaluator action=> bre is not generated so can't evaluate")
            return "BRE is not generated so can't evaluate"

        needOptimized = False
        len_reviewFeedback = len(context.reviewFeedback)
    
        for file,chunks in (context.chunks):
            for i,chunk in enumerate(chunks):
                if len_reviewFeedback==0 or context.reviewFeedback[file][i][2]==False:
                    prompt = self.PROMPT_TEMPLATE.format(code=chunk, BRE=context.BRE[file][i])
                    rsp = await self._aask(prompt)
                    logger.debug(f"Business Logic reviewed {rsp}")

                    temp = rsp.split("\n",1)
                    temp[0] = temp[0].replace("'","").replace('"',"")
                    if len(temp) == 1:
                        score = float(temp)
                        feedback =""
                    else:
                        score = float(temp[0])
                        feedback = temp[1]

                    if len_reviewFeedback == 0:
                        context.reviewFeedback[file].append([score,feedback,True])
                    else:
                        context.reviewFeedback[file][i] = [score,feedback,True]
                    logger.info(f"score is {score} and feedback is {feedback}")

                    if score< context.thresholdScore:
                        needOptimized = True

        if needOptimized == False:
                return "score is more than threshold value so our goal is acheived and no more action needed"

        logger.info("Inside BRE_Evaluator action=> returning less score ")
        return "score is less than threshold so we need to optimize prompt"

        
class BRE_OptimisedGenerator(Action):
    # PROMPT_TEMPLATE: str = """You are a prompt Optimizer expert, Now analyze the below provided cobol code and Optimize the provided prompt to feed to an llm to efficiently extract buisness requirements.
    # Only provide the Optimized prompt, DO NOT HALUCINATE.
    # prompt: {prompt},
    # Feedback: {feedback}\n"
    # Return: Only Return the Optimized prompt in the following format
    # {{ Optimized Prompt: ......}}
    # """

    PROMPT_TEMPLATE : str ="""You are expert in optimizing the business requirement extraction from cobol code using provided feedback. 
    Analyze the provided COBOL code and feedback to generate full business rules effectively and error-free.
    extract all the business requirement generated from code that should comply with feedback, DO NOT HALUCINATE.
    code: {code} \n
    feedback: {feedback}\n
    Return: Only return Optimized business requirements extracted from the whole code in response.
    Note : Clearly mention declaration/defination of variables, default value, functions or any looping condition.
    Constraint: Ensure that the business rules are accurately extracted from the code and align with the feedback provided.If feedback mention some point/validation which is not present in code then don't include that point in business rules.
    Please ensure that your analysis is strictly limited to the content of the code provided. Do not include any information, assumptions, or interpretations that are not explicitly present in the code. Focus solely on the details provided within the code itself, without introducing any external context or inferences.
    """
    

    BRE_Generator_PROMPT : str =""

    name: str = "OptimisedGenerator"
    desc : str = "This action will generate optimize BRE using feedback."
 
    async def run(self, history: str):
        # code: str, prompt: str
        logger.info("---At BRE_OptimisedGenerator Action---")

        context = BRE_util()

        if len(context.BRE)==0 :  
            logger.info("Inside BRE_OptimisedGenerator action=> bre is not generated so can't optimize")
            return "BRE is not generated so can't optimize"
        
        if len(context.reviewFeedback)==0: 
            logger.info("Inside BRE_OptimisedGenerator action=> review feedback is not generated so can't optimize")
            return "Review feedback is not generated so can't optimize"
        
        for file,chunks in (context.chunks):
            for i,chunk in enumerate(chunks):
                if context.reviewFeedback[file][i][0] < context.thresholdScore:
                    prompt = self.PROMPT_TEMPLATE.format(code=chunk,feedback=context.reviewFeedback[file][i][1])
                    rsp = await self._aask(prompt)
                    logger.info(f"Optimized bre is generated {rsp}")
                    context.BRE[file][i] = rsp
                    context.reviewFeedback[file][i][2] = False
        # prompt = self.PROMPT_TEMPLATE.format(prompt=context.BRE_Generator_PROMPT_TEMPLATE,feedback=context.reviewFeedback)
        # rsp = await self._aask(prompt)
        # logger.info(f"Optimized prompt is generated {rsp}")
        # BRE_Generator_PROMPT = rsp

        # prompt = BRE_Generator_PROMPT.format(code=context.chunks)
        # rsp = await self._aask(prompt)
        # logger.info(f"Business Logic Extracted uhsing optimized prompt {rsp}")
        # context.BRE = rsp

        return "Optimized BRE is generated."
    
class Document_Generator_Action(Action):
    """This Action will accessing, parsing raw business data and extract the code from it"""
 
    name : str = "Document_Generator"


    async def run(self, path: str):
        logger.info("---At Document_Generator Parser Action---")
    

        folder_name = "BRE_REPORTS"
        # Target_directory =  os.path.join(DEFAULT_WORKSPACE_ROOT,"MetaGPT")
        folder_path = os.path.join(DEFAULT_WORKSPACE_ROOT, folder_name)
        logger.debug(f"Folder path where file will create: {folder_path}")
        context = BRE_util()
        for file,BRE in context.BRE.items():
         
            file_name = file.replace(".cbl", "_BRE_REPORT.txt")
            file_path = os.path.join(folder_path, file_name)
            logger.debug(f"file path where file will save: {file_path}")
            try:
                # Create the directory if it doesn't exist
                if not os.path.exists(folder_path):
                    os.makedirs(folder_path)
    
                # Write the content to the file
                with open(file_path, 'w') as file:

                    for i,bre in enumerate(BRE):
                        logger.debug(f"saving {i+1} chunk for {file=}")
                        # logger.debug(f"chunk:{context.chunks[i]}")
                        # file.write(f"code chunk :- \n {context.chunks[i]}")
                        file.write(f"\n Business Requirement Extracted for chunk {i}:- \n\n")   # chunk 1 -appended 2- brief all bre
                        file.write(bre)
                        file.write(f"\n {'--'*15}\n")
    
                logger.info(f"File saved as {file_path}")
            except Exception as e:
                logger.error(f"Failed to save file {file_path}: {e}")
                return f"Failed to save file {file_path}"
       
        return f"File created successfully at {file_path}"

 
   