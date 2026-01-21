'''

'''
from typing import Optional,List, Union,Annotated

from networkx import union
from pydantic import BaseModel, Field
from langchain_deepseek import ChatDeepSeek
from localLLMConfiger import office_chat_model as model
# from localLLMConfiger import qwenModel as model
import fiddlerConfiger
from langchain.messages import HumanMessage, AIMessage, SystemMessage,ToolMessage
from langchain.agents.structured_output import ToolStrategy,ProviderStrategy
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.checkpoint.memory import InMemorySaver # 增加上下文记忆功能


from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from typing_extensions import TypedDict
'''
class ProductRating(TypedDict):
    """产品评分

    Attributes:
        title: 评分范围： 1 - 5分
        comment: 评论内容
    """
    title: Annotated[int, ..., "评分范围：1-10分"]    
    comment: Annotated[str,...,"评论"]
'''


class ProductRating(BaseModel):
    rating: int | None = Field(description="评分范围：1-10分", ge=1, le=5)
    comment: str = Field(description="评论")

from langchain.agents.structured_output import StructuredOutputValidationError
agent = create_agent(
    model=model,
    tools=[],
    response_format=ToolStrategy(schema=ProductRating,handle_errors=StructuredOutputValidationError),  # Default: handle_errors=True
    system_prompt="您是一位能够解析产品评论的得力助手。请勿虚构任何字段或值。"
)
for chunk in agent.stream({
       "messages": [{"role": "user", "content": "解读一下：超棒的产品，如果满分10分，我给10分！"}]},stream_mode="values"):
           chunk["messages"][-1].pretty_print() 


'''
result = agent.invoke({
    "messages": [{"role": "user", "content": "解读一下：超棒的产品，如果满分10分，我给10分！"}]
})


print(result["structured_response"])
print(type(result["structured_response"]))
'''    