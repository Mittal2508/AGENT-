from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from typing import TypedDict

api_key = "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"

llm = ChatOpenAI(
    model="gpt-4o",
    api_key=api_key
)


class State(TypedDict):
    topic: str
    arguments: list


def llm_call(prompt):
    response = llm.invoke([
        {"role": "system", "content": "You are a Professional and experienced blog writer with 10 years of experience"},
        {"role": "user", "content": prompt}
    ])
    return response.content


def create_dialog(arg_list):
    str1 = ""
    for arg in arg_list:
        str1 += str(arg) + "\n"
    return str1


def blog_researcher(s):
    result = llm_call(
        f"You are professional blog writer. Research topics that can be included in a good blog on topic {s['topic']}"
    )

    args = s["arguments"] + [result]

    print("Topics That Needed to include:", result)

    return {"arguments": args}


def blog_writer(s):
    result = llm_call(
        f"You are experienced blog writer with 10+ years of experience. Write a short professional blog on {s['topic']}. Include all topics given in {s['arguments']}"
    )

    args = s["arguments"] + [result]

    print("Blog is:", result)

    return {"arguments": args}


def blog_reviewer(s):
    result = llm_call(
        f"You are professional in blog writing. Review the given blog {s['arguments']} on topic {s['topic']}. Give a fair rating between 0 to 5. Return only rating."
    )

    print("Blog Rating:", result)

    args = s["arguments"] + [result]

    return {"arguments": args}


graph_debate = StateGraph(State)


def route(s):
    rating = float(s["arguments"][-1].strip())

    if rating >= 4:
        return END
    else:
        return "blog_writer"


graph_debate.add_node("blog_researcher", blog_researcher)
graph_debate.add_node("blog_writer", blog_writer)
graph_debate.add_node("blog_reviewer", blog_reviewer)

graph_debate.add_edge(START, "blog_researcher")
graph_debate.add_edge("blog_researcher", "blog_writer")
graph_debate.add_edge("blog_writer", "blog_reviewer")

graph_debate.add_conditional_edges("blog_reviewer", route)

app = graph_debate.compile()


result = app.invoke(
    {"topic": "Is AI beneficial for humanity?", "arguments": []}
)

print("\nFinal Result:", result)