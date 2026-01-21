'''

'''
from typing import Optional,List,Union

from networkx import union
from pydantic import BaseModel, Field
from langchain_deepseek import ChatDeepSeek
from localLLMConfiger import office_chat_model as model
# from localLLMConfiger import qwenModel as model
import fiddlerConfiger
from langchain.agents import create_agent
from langchain.messages import HumanMessage, AIMessage, SystemMessage,ToolMessage
from langchain.agents.structured_output import ToolStrategy,ProviderStrategy
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.checkpoint.memory import InMemorySaver # 增加上下文记忆功能



class ContactInfo(BaseModel):
    name: str = Field(description="人员姓名")
    email: str = Field(description="Email地址")

class EventDetails(BaseModel):
    event_name: str = Field(description="事件名字")
    date: str = Field(description="事件日期")

class Combined(BaseModel):
    contact: ContactInfo
    event: EventDetails

agent = create_agent(
    model,
    # response_format=ToolStrategy(Union[ContactInfo,EventDetails])
    response_format=ToolStrategy(schema=Union[ContactInfo,EventDetails])
    )

humanMsg = HumanMessage(content="提取信息: 张三 (zx@email.com) 打算在10月15日组织一场技术会议")
result = agent.invoke({
    "messages":[humanMsg]
})
print(result["structured_response"])
print(type(result["structured_response"]))