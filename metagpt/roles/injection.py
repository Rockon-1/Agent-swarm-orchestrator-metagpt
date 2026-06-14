from metagpt.roles.role import Role
import metagpt.actions.BRE_actions as a


class Ingestion(Role):

    profile: str = "Ingestion role"

    @staticmethod
    def get_desc() -> str:
        return "import the code from the repository and prepare it for further processing."
    
    @staticmethod
    def get_profile() -> str:
        return "Ingestion role"

    def __init__(self, **kwargs) -> None:
        n_round= kwargs.pop('n_round', 1)
        super().__init__(**kwargs)
        # Initialize actions specific to the role
        self.set_actions([a.RepositoryCodeParser_Action])


    
