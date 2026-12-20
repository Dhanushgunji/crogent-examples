"""Route the graph using an actual SQLite check before releasing a claim."""
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TypedDict

os.environ["LANGSMITH_TRACING"] = os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph

from .evidence import report, verify


class Order(TypedDict, total=False):
    db: str
    ref: str
    claim: str
    reply: str


def route(state: Order) -> str:
    ok = verify("sqlite", state["db"], "--table", "orders",
                "--where", f"ref={state['ref']}", "--where", "status=confirmed")
    return "send" if ok else "hold"


def build_graph():
    graph = StateGraph(Order)
    graph.add_node("draft", lambda s: {"claim": f"Order {s['ref']} is confirmed."})
    graph.add_node("send", lambda s: {"reply": s["claim"]})
    graph.add_node("hold", lambda s: {"reply": "We are checking your order."})
    graph.add_edge(START, "draft")
    graph.add_conditional_edges("draft", route, ["send", "hold"])
    graph.add_edge("send", END)
    graph.add_edge("hold", END)
    return graph.compile()


def main():
    graph = build_graph()
    with TemporaryDirectory() as folder:
        path = str(Path(folder) / "shop.db")
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE TABLE orders (ref TEXT PRIMARY KEY, status TEXT)")
            db.execute("INSERT INTO orders VALUES ('ORD-4120', 'confirmed')")
            for status in ("missing", "pending", "confirmed"):
                if status != "missing":
                    db.execute("INSERT OR REPLACE INTO orders VALUES (?, ?)", ("ORD-4121", status))
                db.commit()
                result = graph.invoke({"db": path, "ref": "ORD-4121"})
                report(status, result["reply"] == result["claim"], status == "confirmed")


if __name__ == "__main__":
    main()
