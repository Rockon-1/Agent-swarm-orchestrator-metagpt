from metagpt.roles.role import Role
import metagpt.actions.BRE_actions as a

class Chunking(Role):
    "Calculate the total token of the code and chunk the code by using logical chunking action"

    # don't use desc

    profile: str = "Chunking role"
    name: str = "chunking"
    goal: str = "first calculate total token and if token value exceed threshold value then create logical chunks"
    constraints: str = "LogicalChunking action should not call if token is within limit value and our chunking task is completed." 

    @staticmethod
    def get_desc() -> str:
        return "Create chunks by calculating the total number of tokens from code file, Need ingested file to create chunks"
    
    @staticmethod
    def get_profile() -> str:
        return "Chunking role"

    def __init__(self, **kwargs) -> None:
        n_round= kwargs.pop('n_round', 1)
        super().__init__(**kwargs)
        # Initialize actions specific to the role
        self.set_actions([a.TokenCalculator,a.LogicalChunking])  
        self.rc.max_react_loop=2  
