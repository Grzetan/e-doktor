from engine.utils import EnginePack, EngineOutput
from engine.session import Session

engine: EnginePack = EnginePack()
session: Session = Session()

print(engine.get_first_message())

while True:
    res: str = input()
    session.response = res
    output: EngineOutput = engine.process(session)
    if output.is_final:
        print(output.ranking)
        break

    print(session.last_question.question)
