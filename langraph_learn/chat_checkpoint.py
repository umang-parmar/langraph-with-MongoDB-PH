from typing_extensions import Annotated, TypedDict
from langgraph.graph import StateGraph,START, END 
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.mongodb import MongoDBSaver


llm = init_chat_model(
    model= "",
    model_provider="openai"
)

class State(TypedDict):
    messages: Annotated[list, add_messages]    

def chatbot(state: State):
    response = llm.invoke(state.get("messages"))
    return {"messages":[response]}

graph_builder = StateGraph(State) 

graph_builder.add_node("chatbot",chatbot)

graph_builder.add_edge(START,"chatbot")
graph_builder.add_edge("chatbot",END)

graph = graph_builder.compile() 

def compile_graph_with_checkpoiter(checkpointer):
    return graph_builder.compile(checkpointer=checkpointer)

with MongoDBSaver.from_conn_string("mongodb://127.0.0.1:27017/test") as checkpointer:
    
    graph_with_checkpointer = compile_graph_with_checkpoiter(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "umang"
        }
    }

    # updated_state = graph_with_checkpointer.invoke(State({"messages":["Hey, My name is Umang Parmar"]}) # (update this) what is my name?
    #                                             ,config,
    #                                             )  its difficult to read just stream it
    for chunk in graph_with_checkpointer.stream(
        State({"messages": ["what is my name?"]}),
        config,
        stream_mode="values"
    ):
        chunk["messages"][-1].pretty_print()

    print("\n\nupdated_state", updated_state)
#Checkpointer (umang) = Hey, My name is Umang Parmar this is saved after these state update and ask in state what is my name?
#All HISTORY ARE STORED IN STATE


#chay.py ma Updation Karta
# pip install -U pymongo langgraph langgraph-checkpoint-mongodb 

