from metagpt.roles import Role, RoleReactMode   
import asyncio
import typer
from metagpt.team import Team
from pydantic import ConfigDict

from roles_list import TaskType
from metagpt.schema import Message
from metagpt.logs import logger
from metagpt.schema import TaskResult
from metagpt.roles.BRE_generator import BRE_Extractor
from metagpt.roles.chunking import Chunking
from metagpt.roles.injection import Ingestion   
from metagpt.roles.document_generator import Document_Generator

app = typer.Typer()
# roles={"Product Manager":"Represents a Product Manager role responsible for product development and management.","Architect":"Represents an Architect role in a software development process.",
#        "ProjectManager":"Represents a Project Manager role responsible for overseeing project execution and team efficiency.","Customer":"Represents a Customer role responsible for providing feedback and requirements for the project.",
#        "Chunking Agent":"Represents a Chunking Agent role responsible for breaking down complex tasks into smaller, manageable chunks."
#        }


class PlanExecuteRole(Role):

    model_config = ConfigDict(arbitrary_types_allowed=True, extra="allow")

    """
    Represents a PlannerRole role responsible for creating plan.

    Attributes:
        name (str): Name of the  PlannerRole.
        profile (str): Role profile, default is 'PlannerRole'.
        goal (str): Goal of the PlannerRole.
        constraints (str): Constraints or limitations for the PlannerRole.
    """

    name: str = "Alice"
    profile: str = "PlannerRole"
    # desc: str = "Represents a PlannerRole role responsible for creating plan."
    # goal: str = "efficiently create a successful plan for given problem and user expectations using given roles.select only relevant roles only. It is possible to select multiple roles and some roles may not be relevant to the problem.\nAvailable roles are:- "+",".join(roles.keys())
    # constraints: str = "utilize the same language as the user requirements for seamless communication"
    todo_action: str = ""
    n_round: int = 1

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.rc.react_mode = RoleReactMode.PLAN


    async def run(self, with_message=None) -> Message | None:
        rsp= await super().run(with_message=with_message)
        tasks=[]

        for r in self.planner.plan.tasks:
            if r.task_type == "other":
                logger.error(f"Task type is not defined for task {r.task_id} {r.instruction}")
                raise NotImplementedError() 
            tasks.append(r.task_type)
        tasktype=TaskType()
        #
        # creating and adding roles in existing environment
        roles=[tasktype.getGuidanceRole(r)(n_round=self.n_round) for r in tasks]
        # roles={r: TaskType.getGuidanceRole(r)(n_round=self.n_round) for r in tasks}
        print(f"roles needed for the task are {tasks}")

        self.rc.env.add_roles(roles)

        #executing plan
        rsp=await self.execute_plan(rsp,roles)

        return rsp
    
    async def execute_plan(self,rsp,roles):
        #executing plan

        while self.planner.current_task:
            task = self.planner.current_task
            logger.info(f"\nReady to take on task {task}")

            # take on current task
            # task_result = await self._act_on_task(task)

            # role_profile=task.task_type.removesuffix(" role")
            # role_profile=TaskType.getGuidanceRole(task.task_type).get_profile()

            rsp=await self.rc.env.roles[task.task_type].run(self.planner.current_task.instruction)
            # rsp=await roles[task.task_type].run(self.planner.current_task.instruction)

            
            task_result=TaskResult(code='', result=rsp.content, is_success=True)
            await self.planner.confirm_task(self.planner.current_task, task_result, "completed")
        return rsp
     


@app.command()
def main(
    idea: str = typer.Argument(default="extract  business logic in a chunk from cobol file and export to a document, Please evaulate and optimize the requirement to make sure good quality of business logic generate.", help="Idea for the project."),
    # Extract business requirements from chunks created by the total tokens present in the ingested COBOL file. Optimize the extracted requirements and save the output in a file.please maintain good quality of business logic"
    # default="create a snake-ladder game" , 
    # "extract  business logic in a chunk from cobol file and save in a file, maintain good quality of business logic"
    investment: float = typer.Option(default=3.0, help="Dollar amount to invest in the AI company."),
    n_round: int = typer.Option(default=3, help="Number of rounds for the simulation."),
):
    """
    :param idea:Idea for the project., such as "create a snake-ladder game"
    :param investment: contribute a certain dollar amount to watch the debate
    :param n_round: maximum rounds for the simulation
    :return:
    """
    # TaskType.initialize_roles()
    team = Team()

    # p=BRE_Extractor(n_round=3)
    # p=Document_Generator(n_round=3)
    # p=Chunking(n_round=3)
    # p= Injection(n_round=3)

    # team.hire([p])
    # team.invest(investment)
    # idea="Extract the business logic from the code and generate the business requirements"
    # team.run_project(idea, send_to=p) 
    # asyncio.run(team.run(n_round=5))


    p=PlanExecuteRole()
    p.n_round=n_round
    team.hire([p])
    team.invest(investment)
    team.run_project(idea, send_to=p) 
    asyncio.run(team.run(n_round=1))

if __name__ == '__main__':
    print("starting the app")
    app()
