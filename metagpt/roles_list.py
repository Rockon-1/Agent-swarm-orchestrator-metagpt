from enum import Enum

from pydantic import BaseModel
from typing import Any
from metagpt.roles import (
        Role,
        Architect,
        Engineer,
        ProductManager,
        ProjectManager,
        QaEngineer,
    )
from metagpt.roles.injection import Ingestion
from metagpt.roles.document_generator import Document_Generator
from metagpt.roles.BRE_generator import BRE_Extractor
from metagpt.roles.BRE_optimizer import BRE_Optimizer
from metagpt.roles.chunking import Chunking
from metagpt.utils.singleton import Singleton



# from metagpt.prompts.task_type import (
#     DATA_PREPROCESS_PROMPT,
#     EDA_PROMPT,
#     FEATURE_ENGINEERING_PROMPT,
#     IMAGE2WEBPAGE_PROMPT,
#     MODEL_EVALUATE_PROMPT,
#     MODEL_TRAIN_PROMPT,
# )


class TaskTypeDef():
    name: str
    desc: str = ""
    guidance: Any 
    def __init__(self, name: str, desc: str = "", guidance: Any = None):
        self.name = name
        self.desc = desc
        self.guidance = guidance



class TaskType(metaclass = Singleton):
    """By identifying specific types of tasks, we can inject human priors (guidance) to help task solving"""

    # OTHER = TaskTypeDef(name="other", desc="Any tasks not in the defined categories")
    roles=[]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        l=Role.__subclasses__()   #give all roles
        l=[r for r in l if not r.__name__.__contains__("PlanExecuteRole")]
 
        for r in l:
            t = TaskTypeDef(name=r.get_profile(), desc=r.get_desc(), guidance=r)
            self.roles.append(t)
        t = TaskTypeDef(name="other", desc="Any tasks not in the defined categories")
        self.roles.append(t)
     

    # @property
    # def type_name(self):
    #     return self.value.name

    # @classmethod
    # def get_type(cls, type_name):
    #     for member in cls:
    #         if member.type_name == type_name:
    #             return member.value
    #     return None
    
    @classmethod
    def getGuidanceRole(cls, type_name):
        for member in cls.roles:
            if member.name == type_name:
                return member.guidance
        return None
    
    @classmethod
    def getRolesList(cls):
        return cls.roles
        # available_agents_details = {name: cls() for name, cls in globals().items() if inspect.isclass(cls) and name.endswith("Agent")}
    




# class TaskType(Enum):
#     """By identifying specific types of tasks, we can inject human priors (guidance) to help task solving"""

#     Injection_Role = TaskTypeDef(
#         name="Injection role",
#         desc="For importing the code from the repo using Repository parser action",
#         guidance=Injection,
#     )
#     Chunking_Role = TaskTypeDef(
#         name="Chunking role",
#         desc="calculate the total token of the code and chunking the code by using logical chunking action.",
#         guidance=Chunking,
#     )   
#     BRE_Generator_Role = TaskTypeDef(
#         name="BRE Extractor role",
#         desc="For extracting the logic from the code and generating the business logic.",
#         guidance=BRE_Extractor,
#     ) 
#     # BRE_Extractor_Role = TaskTypeDef(
#     #     name="BRE Extractor role",
#     #     desc="For extracting the business requirement logic from the code.",
#     #     guidance="BRE_Extractor_PROMPT",
#     # )
#     # BRE_Evaluator_Role = TaskTypeDef(
#     #     name="BRE evaluator role",
#     #     desc="Evaluate the extracted business requirement with the provided code and outputs the evaluation grades to make sure extracted logic is correct.",
#     #     guidance="BRE_EVALUATOR_PROMPT",
#     # )
#     # BRE_Prompt_Optimizer_Role = TaskTypeDef(
#     #     name="BRE prompt optimizer role",
#     #     desc="For Optimizing the prompt to improve the extraction of business logic for the given code if previous prompt is not good enough.",
#     #     guidance="BRE_PROMPT_OPTIMIZER_PROMPT",
#     # )
#     Document_Generator_Role = TaskTypeDef(
#         name="Document Generator role",
#         desc="saving useful information in a document for future reference.",
#         guidance=Document_Generator,
#     )
#     ProjectManager_Role = TaskTypeDef(
#         name="Project Manager role",
#         desc="create tasks/User stories by analyzing system design, PRD/technical design and also obtain useful information like dependencies/prerequisite modules can be used.",
#         guidance=ProjectManager,
#     )    
#     Engineer_Role = TaskTypeDef(
#         name="Engineer role",
#         desc="write elegant, readable, extensible, efficient code.",
#         guidance=Engineer,
#     )  
#     QaEngineer_Role = TaskTypeDef(
#         name="QaEngineer role",
#         desc="Write comprehensive and robust tests to ensure codes will work as expected without bugs after code is written.",
#         guidance=QaEngineer,
#     )     
#     Architect_Role = TaskTypeDef(
#         name="Architect role",
#         desc="design a concise, usable, complete software system design.",
#         guidance=Architect,
#     )      




#     # EDA = TaskTypeDef(
#     #     name="eda",
#     #     desc="For performing exploratory data analysis",
#     #     guidance=EDA_PROMPT,
#     # )
#     # DATA_PREPROCESS = TaskTypeDef(
#     #     name="data preprocessing",
#     #     desc="For preprocessing dataset in a data analysis or machine learning task ONLY,"
#     #     "general data operation doesn't fall into this type",
#     #     guidance=DATA_PREPROCESS_PROMPT,
#     # )
#     # FEATURE_ENGINEERING = TaskTypeDef(
#     #     name="feature engineering",
#     #     desc="Only for creating new columns for input data.",
#     #     guidance=FEATURE_ENGINEERING_PROMPT,
#     # )
#     # MODEL_TRAIN = TaskTypeDef(
#     #     name="model train",
#     #     desc="Only for training model.",
#     #     guidance=MODEL_TRAIN_PROMPT,
#     # )
#     # MODEL_EVALUATE = TaskTypeDef(
#     #     name="model evaluate",
#     #     desc="Only for evaluating model.",
#     #     guidance=MODEL_EVALUATE_PROMPT,
#     # )
#     # IMAGE2WEBPAGE = TaskTypeDef(
#     #     name="image2webpage",
#     #     desc="For converting image into webpage code.",
#     #     guidance=IMAGE2WEBPAGE_PROMPT,
#     # )
#     OTHER = TaskTypeDef(name="other", desc="Any tasks not in the defined categories")

#     # # Legacy TaskType to support tool recommendation using type match. You don't need to define task types if you have no human priors to inject.
#     # TEXT2IMAGE = TaskTypeDef(
#     #     name="text2image",
#     #     desc="Related to text2image, image2image using stable diffusion model.",
#     # )
#     # WEBSCRAPING = TaskTypeDef(
#     #     name="web scraping",
#     #     desc="For scraping data from web pages.",
#     # )
#     # EMAIL_LOGIN = TaskTypeDef(
#     #     name="email login",
#     #     desc="For logging to an email.",
#     # )

#     @property
#     def type_name(self):
#         return self.value.name

#     @classmethod
#     def get_type(cls, type_name):
#         for member in cls:
#             if member.type_name == type_name:
#                 return member.value
#         return None
    
#     @classmethod
#     def getGuidanceRole(cls, type_name):
#         for member in cls:
#             if member.type_name == type_name:
#                 return member.value.guidance
#         return None
    
#     @classmethod
#     def getRolesList(cls):
#         l=Role.__subclasses__()
#         t= [r for r in l if not r.__name__.__contains__("PlanExecuteRole")]
#         print(l,len(l))
#         print(t,len(t))
#         a=l[7].get_desc()
#         b= l[7].get_profile()
#         return l
#         # available_agents_details = {name: cls() for name, cls in globals().items() if inspect.isclass(cls) and name.endswith("Agent")}
    

