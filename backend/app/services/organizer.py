from typing import Dict, List, Any
from pathlib import Path
from .llm import LLMClient
from .doc_processing import load_text_from_path


def organize_files(file_id_to_path: Dict[str, Path], structure_model: Dict[str, Any]) -> Dict[str, Any]:
    labels = list(structure_model.keys())
    llm = LLMClient()

    mapping = []
    structure_tree = {"name": "Project", "children": []}
    category_to_children = {label: {"name": label, "children": []} for label in labels}

    for file_id, path in file_id_to_path.items():
        text = load_text_from_path(path)[:10000]
        predicted = llm.classify(text, labels) if labels else "Uncategorized"
        if predicted not in labels:
            predicted = labels[0] if labels else "Uncategorized"
        rel_path = f"{predicted}/{path.name}"
        mapping.append({
            "file_id": file_id,
            "original_name": path.name,
            "category": predicted,
            "path_in_structure": rel_path,
        })
        category_to_children[predicted]["children"].append({"name": path.name})

    structure_tree["children"] = list(category_to_children.values())

    return {"structure_tree": structure_tree, "mapping": mapping} 