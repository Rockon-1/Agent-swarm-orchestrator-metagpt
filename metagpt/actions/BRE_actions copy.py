from metagpt.actions import Action
from metagpt.roles import Role
from metagpt.schema import Message
from metagpt.logs import logger
 
result=[]

class RepositoryCodeParser_Action(Action):
    """This Action will accessing, parsing raw business data and extract the code from it"""
 
    name : str = "RepositoryCodeParser"
 
    async def run(self, path: str):
        logger.info("---At Repository Code Parser Action---")
        logger.info("--- Returning the code---")
        return "REPOSITORY CODE PARSER RETURNING CODE"
 
class TokenCalculator(Action):
    """This Action will calculate the total number tokens and return token count"""
 
    name : str = "TokenCalculator"
 
    async def run(self, code: str):
        logger.info("---At TokenCalculator Action---")
        logger.info("Calculated and returning the Token size")
        return "Total TOKEN is 500 and threshold value is 1000 since it is within the threshold value so we don't need to perform any chunking action."
        # return "Total TOKEN is 7500 and threshold value is 1000 so it is exceeding the threshold value"
   
class LogicalChunking(Action):
    """This Action will segments and organizes the parsed code into logical, meaningful chunks"""
 
    name : str = "LogicalChunking"
 
    async def run(self, code: str):
        logger.info("---At LogicalChunking Action---")
        logger.info("Returning the chunkings")
        return "LOGICAL CHUNKING are successfully created"
   
class BRE_Generator_Action(Action):
    PROMPT_TEMPLATE: str = """
    code: {code}
    Analyze the code and extract the business logic from it :
    """
 
    name: str = "BRE_Generator"
 
    async def run(self, history: str):
        # , code: str
        logger.info("---At BRE Generator Action---")
        # prompt = self.PROMPT_TEMPLATE.format(code=code)
        # rsp = await self._aask(prompt)

        global result
        result=[7]

        return "Business Logic Extracted. Now we need to evaluate the business logic"
   
class BRE_Reviewer_Action(Action):
    PROMPT_TEMPLATE: str = """
    code: {code},
    BRE: {BRE},
    Analyze the code and BRE, And grade the business logic is matching with the code :
    """
 
    name: str = "BRE_Reviewer"
    temp: int=1
 
    async def run(self,history: str):
        # code: str
        # BRE: str
        logger.info("---At BRE Evaluator Action---")
        # prompt = self.PROMPT_TEMPLATE.format(code=code, BRE=BRE)
        # rsp = await self._aask(prompt)

        global result
        if len(result)==0:
            logger.info("Inside BRE_Evaluator action=> bre is not generated so can't evaluate")
            return "BRE is not generated so can't evaluate"

        #  "score is 4.5 which is less than threshold value 6 so we have to optimize the prompt"
        if self.temp==0:
            return "score is 8.5 which is more than threshold value 6 so our goal is acheived and no more action needed"
        self.temp-=1
        logger.info("Inside BRE_Evaluator action=> returning less score ")
        return "score is less than threshold so we need to optimize prompt"
        
class BRE_OptimisedGenerator(Action):
    PROMPT_TEMPLATE: str = """
    code: {code},
    prompt: {prompt},
    Analyze the prompt and code, And get me with the most optimial prompt to feed a llm to extract best Buisness logic:
    """
    name: str = "PromptOptimizer"
 
    async def run(self, history: str):
        # code: str, prompt: str
        logger.info("---At BRE Prompt Optimizer Action---")
        # prompt = self.PROMPT_TEMPLATE.format(code=code, prompt=prompt)
        # rsp = await self._aask(prompt)

        global result
        result=[7]

        return "Optimized BRE is generated."
    
class Document_Generator_Action(Action):
    """This Action will accessing, parsing raw business data and extract the code from it"""
 
    name : str = "Document_Generator"
 
    async def run(self, path: str):
        logger.info("---At Document_Generator Parser Action---")
        logger.info("--- file created---")
        return "document file created"
 
   