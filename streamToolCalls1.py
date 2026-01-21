'''
  学习流式系统的使用方法
'''

from langchain.agents import create_agent
from localLLMConfiger import office_chat_model as model
import fiddlerConfiger
from langchain.tools import tool
from langchain.agents import create_agent
from langchain.messages import AIMessage, AIMessageChunk, AnyMessage, ToolMessage

from langchain.agents import AgentState

class CustomState(AgentState):
    authenticated: False

def get_weather(city: str) -> str:
    """Get weather for a given city."""

    return f"It's always sunny in {city}!"


agent = create_agent(model, tools=[get_weather])


def _render_message_chunk(token: AIMessageChunk) -> None:
    if token.text:
        print(token.text, end="|")
    if token.tool_call_chunks:
        print(token.tool_call_chunks)

def _render_completed_message(message: AnyMessage) -> None:
    if isinstance(message, AIMessage) and message.tool_calls:
        print(f"Tool calls: {message.tool_calls}") # 获取完整的模型调用工具的消息
    if isinstance(message, ToolMessage):
        print(f"Tool response: {message.content_blocks}") # 获取完整的工具执行结果


input_message = {"role": "user", "content": "北京天气怎么样?"}
for stream_mode, data in agent.stream(
    {"messages": [input_message]},
    stream_mode=["messages", "updates"],  
):
    if stream_mode == "messages":
        token, metadata = data
        if isinstance(token, AIMessageChunk):
            _render_message_chunk(token)  
    if stream_mode == "updates":
        for source, update in data.items():
            if source in ("model", "tools"):  # `source` captures node name
                _render_completed_message(update["messages"][-1])