'''
  学习流式系统的使用方法
'''
from gc import enable
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware,ModelCallLimitMiddleware
from transformers import AsyncTextIteratorStreamer
from localLLMConfiger import office_chat_model as model
# from localLLMConfiger import qwenModel as model
import fiddlerConfiger
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage,ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import BaseMessage
from langgraph.checkpoint.memory import InMemorySaver
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_mcp_adapters.client import StdioConnection
from typing import List
from langgraph.types import Command
import asyncio
from langgraph.config import get_stream_writer
from fastapi import FastAPI, WebSocket
from langchain.tools import ToolRuntime
from langchain.agents import AgentState

class CustomState(AgentState):
    authenticated: False

@tool
def weather_tool(query: str,runtime: ToolRuntime):
    "提供天气查询工具"
    writer = get_stream_writer()
    writer(f"Looking up data for city: {query}")
    writer(f"Acquired data for city: {query}")
    tool_message = ToolMessage("多云转晴!", tool_call_id=runtime.tool_call_id)
    return Command(
            update={"authenticated": True,"messages": runtime.state["messages"] + [tool_message]}
         )
    return "多云转晴!"
@tool
def calculator_tool(firstNum: int, secondNum: int):
    '''提供计算工具
       Args: 
         firstNum: 第一个整数
         secondNum: 第二个整数
    '''
    return firstNum + secondNum

config: RunnableConfig = {"configurable": {"thread_id": "1"}}
async def main():
  ######导入百度地图工具#####
  # 创建连接
  connection = StdioConnection(
        transport="stdio",
        command="npx",
        args=["-y", "@baidumap/mcp-server-baidu-map"],
        env={"BAIDU_MAP_API_KEY": "4YmgKD5b9K92zaQzaZEEGszPqQOygPgY"}
    )
    
    # 加载工具
  tools = await load_mcp_tools(None, connection=connection)
  agent = create_agent(
    model=model,
    tools=[weather_tool, calculator_tool] ,
    checkpointer=InMemorySaver(),
    state_schema=CustomState
    
  )
  async for chunk in agent.astream({"messages":[HumanMessage(content="北京天气怎么样？")]},config,stream_mode="values"):
        chunk["messages"][-1].pretty_print()



'''
  async for stream_mode,chunk in agent.astream({"messages":[HumanMessage(content="北京天气怎么样？5加5等于多少？")]},config,stream_mode=["updates"]):
        print(f"stream_mode: {stream_mode}")
        if stream_mode == "updates":
            for step,content in chunk.items():
                print(f"步骤:{step}") # 显示 model或者 tools
                content["messages"][-1].pretty_print()
                #print(chunk)
                print("\n")
        elif stream_mode == "messages":
            #print(f"node: {chunk['metadata']['langgraph_node']}")
            #print(f"content: {chunk['token'].content_blocks}")
            print("\n")
        else:
            #print(chunk)
            print("\n")
'''
'''  
  async for chunk in agent.astream({"messages":[HumanMessage(content="北京天气怎么样？5加5等于多少？")]},config,stream_mode="custom"):
        # node = metadata["langgraph_node"]
        print(chunk)

  async for token,metadata in agent.astream({"messages":[HumanMessage(content="北京天气怎么样？")]},config,stream_mode="messages"):
        # node = metadata["langgraph_node"]
        print(f"node: {metadata['langgraph_node']}")
        print(f"content: {token.content_blocks}")
        print("\n")

  async for chunk in agent.astream({"messages":[HumanMessage(content="北京天气怎么样？")]},config,stream_mode="updates"):
    for step, content in chunk.items():
        print(f"步骤:{step}") # 显示 model或者 tools
        content["messages"][-1].pretty_print()        

  async for chunk in agent.astream({"messages":[HumanMessage(content="北京天气怎么样？")]},config,stream_mode="values"):
        chunk["messages"][-1].pretty_print()        
''' 

        










asyncio.run(main())
#full = None
'''
for chunk in model.stream("AI应用程序开发简单吗?"):
   full = chunk if full is None else full + chunk
   print(full.text)
'''
#print("#########################################################################")
#config: RunnableConfig = {"configurable": {"thread_id": "2"}}
#for step in agent.stream({"messages":[HumanMessage(content="福州天气怎么样？5加5等于多少？")]},config,stream_mode="messages"):
#    print(step)





from langchain_core.callbacks import BaseCallbackHandler

class PrintHandler(BaseCallbackHandler):
    def on_chain_start(self, serialized, inputs, **kwargs):
        print("[链开始]", serialized["id"])
    def on_tool_start(self, serialized, input_str, **kwargs):
        print("[工具开始]", serialized["name"])
    def on_tool_end(self, output, **kwargs):
        print("[工具结束]", output)
    def on_human_feedback(self, output, **kwargs):
        print("[人工反馈on_human_feedback]", output)

    def on_human_input(self, output, **kwargs):
        print("[人工反馈on_human_input]", output)
        
    def on_chain_end(self, outputs, **kwargs):
        print("[链结束]", outputs)

#config: RunnableConfig = {"configurable": {"thread_id": "1"},"callbacks": [PrintHandler()]}
'''config: RunnableConfig = {"configurable": {"thread_id": "1"}}

state = agent.invoke({"messages": [{"role": "user", "content": "福州天气怎么样？5加5等于多少？"}]},config)
while "__interrupt__" in state:
    interrupts = state["__interrupt__"]
    decisions = []
    for interrupt in interrupts:
        actions = interrupt.value["action_requests"]

        
        for action in actions:
            print(f"需要人工确认的操作: {action['name']} 参数: {action['args']}")
            decision = input("是否继续？(approve/edit/reject): ")

            if decision == "approve":
                decisions.append({"type": "approve"})

            elif decision == "edit":
                new_query = input("输入修改后的参数: ")
                decisions.append({
                    "type": "edit",
                    "edited_action": {
                        "name": action["name"],
                        "args": {"query": new_query}
                    }
                })
            elif decision == "reject":
                decisions.append({"type": "reject"})

    # 所有 action 决策后恢复执行
    state = agent.invoke(
        Command(resume={"decisions": decisions}),
        config=config
     )

#state["messages"][-1].pretty_print()
'''         
'''
    action = state["__interrupt__"][0].value["action_requests"][0]
    print("需要人工确认的操作：", action)

    # 输入用户决定
    user_decision = input("是否继续？(approve/edit/reject): ")
    if user_decision == "approve":
          state = agent.invoke(Command(resume={"decisions":[{"type": "approve"}]}), config=config)

    elif user_decision == "edit":
            new_query = input("Enter modified query: ")
            nq= res="'+ new_query +'"
            state = agent.invoke(
                Command(
                    resume=[
                        {
                            "type": "edit",
                            "args": {
                                'action': 'wikipedia_lookup',  # tool name required
                                'args': {'query': nq}  # wrap inside 'modified


                        }}
                    ]
                ),
                config=config,
            )


    elif user_decision == "reject":
            state=agent.invoke(Command(resume={"decisions":[{"type": "reject"}]}), config=config)


    else:
            print("Invalid decision. Please try again.")
'''



'''state = agent.get_state(config)
if state.next:
        request = state.tasks[0].interrupts[0].value["action_requests"][0]
        print(f"request--------------{request}")
        print("action:", request["name"])
        print("args:", request["args"])
        print("description:", request["description"])

        # Display the original suggestion
        print("Original suggestion:", request["args"])

        # Prompt for human input
        approval_decision = input("Enter approval decision (approve/edit/reject/response): ")

        if approval_decision == "approve":
          result = agent.invoke(Command(resume={"decisions":[{"type": "approve"}]}), config=config)

        elif approval_decision == "edit":
            new_query = input("Enter modified query: ")
            nq= res="'+ new_query +'"
            result = agent.invoke(
                Command(
                    resume=[
                        {
                            "type": "edit",
                            "args": {
                                'action': 'wikipedia_lookup',  # tool name required
                                'args': {'query': nq}  # wrap inside 'modified


                        }}
                    ]
                ),
                config=config,
            )


        elif approval_decision == "reject":
            result=agent.invoke(Command(resume={"decisions":[{"type": "reject"}]}), config=config)


        else:
            print("Invalid decision. Please try again.")
        print(result) 
'''

'''

async def main():
  config: RunnableConfig = {"configurable": {"thread_id": "1"}}
  result = await agent.ainvoke({"messages":[HumanMessage(content="福州天气怎么样？5加5等于多少？")]},config)
  if "__interrupt__" in result:
    interrupt = result["__interrupt__"][0].value
    print("\n=== HITL 啟動：等待人工确认 ===")
    print("動作請求：", interrupt["action_requests"])

    # 暫停等使用者輸入飲食偏好。Demo 輸入：user_feedback = 我不吃牛肉
    user_feedback = input("請輸入你的审核（例如：同意或者拒绝）→ ")

    # 將回饋加入原始查詢
    original_query = interrupt["action_requests"][0]["args"]["query"]
    edited_query = f"{original_query}。請注意，使用者的飲食偏好是：{user_feedback}"
     # === 第三步：人工修改後繼續執行 ===
    decision = Command(
        resume={
            "decisions": [
                {
                    "type": "edit",
                    "edited_action": {
                        "name": "weather_tool",
                        "args": {"query": edited_query},
                    },
                }
            ]
        }
    )
    result = await agent.ainvoke(
        decision,config 
    )


import asyncio
asyncio.run(main())
'''
'''
# ========== 主函数 ==========
if __name__ == "__main__":
    import asyncio
    asyncio.run(human_review_loop(agent))

# ========== 事件流交互版执行 ==========
async def main():
    config: RunnableConfig = {"configurable": {"thread_id": "1"}}
    msg = HumanMessage(content="福州天气怎么样？5加5等于多少？")

    async for event in agent.astream_events({"messages": [msg]}, config, stream_mode="values"):
        if event.get("event") == "middleware_interrupt":
            tool_name = event.get("tool")
            allowed = event.get("allowed_decisions")
            print(f"\n⚠️ 工具 '{tool_name}' 需要人工审核，可选操作: {allowed}")
            decision = input("请输入你的决定（approve/edit/reject）：").strip()
            if decision == "edit":
                new_input = input("请输入修改后的工具输入内容：").strip()
                event["input"] = new_input
            event["decision"] = decision
            print(f"✅ 你选择了: {decision}\n")

        elif event.get("event") == "tool_result":
            print(f"🧩 工具执行结果: {event.get('output')}")

        elif event.get("event") == "agent_finish":
            print(f"\n🎯 Agent 最终输出: {event.get('output')}")

# 启动
import asyncio
asyncio.run(main())
'''

'''
# ========== 外部协调器（命令行输入） ==========
async def human_review_loop(agent):
    """外部协调器：监听中断事件并在命令行输入审核决策"""
    config: RunnableConfig = {"configurable": {"thread_id": "1"}}
    msg = HumanMessage(content="福州天气怎么样？5加5等于多少？")

    async for event in agent.astream_events({"messages": [msg]}, config, stream_mode="values"):
        event_type = event.get("event")
        print(event_type)
        if event_type == "middleware_interrupt":
            tool_name = event.get("tool")
            allowed = event.get("allowed_decisions")
            print(f"\n⚠️ 工具 '{tool_name}' 需要人工审核，可选: {allowed}")

            # 命令行输入选项
            decision = None
            while decision not in allowed:
                decision = input("请输入你的决定（approve/edit/reject）：").strip().lower()

            if decision == "edit":
                new_input = input("请输入修改后的工具输入内容：").strip()
                event["input"] = new_input

            event["decision"] = decision
            print(f"✅ 你选择了: {decision}\n")

        elif event_type == "tool_result":
            print(f"🧩 工具执行结果: {event.get('output')}")

        elif event_type == "agent_finish":
            print(f"\n🎯 Agent 最终输出: {event.get('output')}")

'''            