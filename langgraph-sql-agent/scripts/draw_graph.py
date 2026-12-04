from pathlib import Path
import sys

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.agent.graph import get_graph


def save_graph():
    """Generate and save the LangGraph workflow diagram."""

    output_dir = PROJECT_ROOT / "docs"
    output_dir.mkdir(parents=True, exist_ok=True)

    graph = get_graph()
    graph_image = graph.get_graph().draw_mermaid_png()

    output_path = output_dir / "langgraph-workflow.png"
    output_path.write_bytes(graph_image)

    print(f"Graph saved to: {output_path}")


if __name__ == "__main__":
    save_graph()