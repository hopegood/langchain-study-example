'''

'''
from typing import Optional,List

from pydantic import BaseModel, Field
from langchain_deepseek import ChatDeepSeek
from localLLMConfiger import office_chat_model as model
# from localLLMConfiger import qwenModel as model
import fiddlerConfiger
from langchain.agents import create_agent
from langchain.messages import HumanMessage, AIMessage, SystemMessage,ToolMessage
from langchain.agents.structured_output import ToolStrategy,ProviderStrategy
from langchain_core.output_parsers import StrOutputParser
person_jsono_schema = {
    "type": "object",
    "description": "Information about a person.",
    "properties": {
        "name": {"type": "string", "description": "The name of the person"},
        "hair_color": {"type": "string", "description": "The color of the person's hair if known"},
        "height_in_meters": {"type": "string", "description": "Height measured in meters"},
    }
}
class Person(BaseModel):
    """Information about a person."""

    # ^ Doc-string for the entity Person.
    # This doc-string is sent to the LLM as the description of the schema Person,
    # and it can help to improve extraction results.

    # Note that:
    # 1. Each field is an `optional` -- this allows the model to decline to extract it!
    # 2. Each field has a `description` -- this description is used by the LLM.
    # Having a good description can help improve extraction results.
    name: Optional[str] = Field(default=None, description="The name of the person")
    hair_color: Optional[str] = Field(
        default=None, description="The color of the person's hair if known"
    )
    height_in_meters: Optional[str] = Field(
        default=None, description="Height measured in meters"
    )


from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an expert extraction algorithm. "
            "Only extract relevant information from the text. "
            "If you do not know the value of an attribute asked to extract, "
            "return null for the attribute's value.",
        ),
        # Please see the how-to about improving performance with
        # reference examples.
        # MessagesPlaceholder('examples'),
        ("human", "{text}"),
    ]
)
#model = ChatDeepSeek(model="deepseek-chat", api_key="sk-c2ce666f52d14d7fbf1cd342e931ce7b", temperature=0,max_tokens=2000)
runnable = prompt | model.with_structured_output(Person)
text = "张三今年56岁,身高1米78,黑头发"
#print(runnable.invoke(text))

'''
    提取多个实体
    当模式适应提取 多个实体 时，它也允许模型在没有相关信息的情况下提取 无实体。 通过提供一个空列表来实现。
这通常是一个 好 的事情！它允许在实体上指定 必需 属性，而不必强制模型检测该实体。
'''

class Data(BaseModel):
    """Extracted data about people."""

    # Creates a model so that we can extract multiple entities.
    people: List[Person]
runnable = prompt | model.with_structured_output(Data)
text = "张三今年56岁,身高1米78,黑头发,李四的头发颜色和张三一样"
# text = ""  #返回空列表
#sysprompt = SystemMessage(content="You are an expert extraction algorithm. Only extract relevant information from the text. If you do not know the value of an attribute asked to extract, return null for the attribute's value.")
sysprompt=SystemMessage(content="You must always output a JSON object with an 'name' key and a 'hair_color' and a 'height_in_meters' key.所有的数据都按字符串类型返回")
'''agent = create_agent(
    model,
    response_format=ToolStrategy(Person)
    )

agent = create_agent(
    model,
    response_format=ProviderStrategy(Person)
    )
'''
from langgraph.checkpoint.memory import InMemorySaver # 增加上下文记忆功能
humanMsg = HumanMessage(content="张三今年56岁,身高1米78,黑头发")
class Person(BaseModel):
    """Information about a person."""
    name: Optional[str] = Field(default=None, description="The name of the person")
    hair_color: Optional[str] = Field(
        default=None, description="The color of the person's hair if known"
    )
    height_in_meters: Optional[str] = Field(
        default=None, description="Height measured in meters"
    )

class ProductRating(BaseModel):
    rating: int | None = Field(description="评分范围：1-10分", ge=1, le=5)
    comment: str = Field(description="评论")

agent = create_agent(
    model,
    response_format=ToolStrategy(schema = ProductRating)
    )

humanMsg = "解读一下：超棒的产品，如果满分10分，我给10分！"
result = agent.invoke({
    "messages":[humanMsg]
})
print(result["structured_response"])
print(type(result["structured_response"]))