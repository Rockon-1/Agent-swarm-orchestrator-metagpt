from metagpt.roles.role import Role
import metagpt.actions.BRE_actions as a

class Document_Generator(Role):
    "Save the extracted business logic in a file for future reference"

    profile: str = "Document Generator role"
    name: str= "Document Generator"

    @staticmethod
    def get_desc() -> str:
        return "saving extracted information in a document for future reference."
    
    @staticmethod
    def get_profile() -> str:
        return "Document Generator role"

    def __init__(self, **kwargs) -> None:
        n_round= kwargs.pop('n_round', 1)
        super().__init__(**kwargs)
        # Initialize actions specific to the role

        self.set_actions([a.Document_Generator_Action])