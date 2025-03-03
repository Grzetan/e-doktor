from langchain_core.prompts import ChatPromptTemplate
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    MessagesPlaceholder,
)
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from enum import StrEnum
from langchain_core.messages import HumanMessage, AIMessage
from interactions.models import Message
from .tools import SymptomTool, DiagnosisTool, Symptom
from engine.definitions import SymptomExtracted, EngineOutput


class Author(StrEnum):
    USER = "USER"
    CHATBOT = "AI"


class Memory:
    def __init__(self, max_length=50):
        self.max_length = max_length
        self.queue: list[tuple[Author, str]] = [(Author.USER, "Cześć!")]

    def push(self, message, author: Author):
        self.queue.append((author, message))
        if len(self.queue) > self.max_length:
            self.queue.pop(0)

    def get_messages(self, n=50):
        messages = []
        for author, msg in self.queue[:n]:
            if author == Author.CHATBOT:
                messages.append(AIMessage(content=msg))
            else:
                messages.append(HumanMessage(content=msg))

        return messages

    def get_last_user_message(self):
        for msg in reversed(self.queue):
            if msg[0] == Author.USER:
                return msg[1]

        return ""


class Agent:
    def __init__(self, symptoms: dict[str, SymptomExtracted]):
        self.prompts: ChatPromptTemplate = ChatPromptTemplate.from_messages(
            [
                SystemMessagePromptTemplate.from_template(
                    f"""
Jesteś online doktorem który diagnozuje pacjentów za pomocą distępnych narzędzi.

Po odpowiedzi użytkownika użyj symptom_tool z wspomnianymi objawami.

Ważne:
- Przekazuj tylko objawy o których była mowa w ostatnim pytaniu, nie w całej rozmowie
- Jeśli użytkownik mówi że nie ma jakiegos objawu to mimo to przekaż ten objawy do symptom_tool
- Objawy przekazywane do symptom_tool muszą być tylko wartościami enumowymi zgodnymi z tym (Przekazuj tylko dokładne wartości z enuma):
{", ".join(Symptom.__members__.values())}
"""
                ),
                MessagesPlaceholder(variable_name="history", optional=True),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        # self.chat: ChatOpenAI = ChatOpenAI(temperature=0.0, model="gpt-4o")
        self.chat: ChatGoogleGenerativeAI = ChatGoogleGenerativeAI(
            temperature=0, model="gemini-1.5-pro"
        )
        self.memory = Memory()
        self.symptoms = symptoms
        self.engine_output = EngineOutput(is_final=False)

    def load_memory(self, messages: list[Message]):
        for msg in messages:
            self.memory.push(
                msg.message, Author.CHATBOT if msg.author == "AI" else Author.USER
            )

    def call(self):
        diagnosis_tool = DiagnosisTool(self.symptoms)
        agent = create_tool_calling_agent(
            self.chat, [SymptomTool(), diagnosis_tool], self.prompts
        )
        agent_executor = AgentExecutor(
            agent=agent,
            tools=[SymptomTool(), diagnosis_tool],
            verbose=False,
        )
        output = agent_executor.invoke({"history": self.memory.get_messages()})

        self.symptoms = diagnosis_tool.symptoms
        self.engine_output = diagnosis_tool.output
        return output["output"]
