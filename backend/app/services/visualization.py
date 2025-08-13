from typing import Dict, Any, List


def build_agent1_visualization(entities: List[Dict[str, Any]]) -> Dict[str, Any]:
    nodes = []
    links = []
    for idx, ent in enumerate(entities):
        nodes.append({
            "id": f"n{idx}",
            "label": ent.get("name", f"Item {idx}"),
            "group": ent.get("type", "entity"),
        })
    return {"graph": {"nodes": nodes, "links": links}, "tables": {"entities": entities}}


def build_agent2_visualization(tree: Dict[str, Any]) -> Dict[str, Any]:
    return {"tree": tree} 