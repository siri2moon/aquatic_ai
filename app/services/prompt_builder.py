from __future__ import annotations

import json


def build_image_prompt(specs: dict) -> str:
    """Convert aquarium specs JSON into a detailed image generation prompt."""
    parts = [
        "Photorealistic, highly detailed image of a freshwater aquarium.",
        "Professional aquascaping photography, shot with a DSLR, sharp focus, studio lighting.",
    ]

    if style := specs.get("style"):
        parts.append(f"Style: {style} aquascaping.")

    if tank_size := specs.get("tank_size"):
        parts.append(f"Tank: {tank_size}.")

    if hardscape := specs.get("hardscape"):
        if isinstance(hardscape, list):
            parts.append(f"Hardscape: {', '.join(hardscape)}.")
        else:
            parts.append(f"Hardscape: {hardscape}.")

    if plants := specs.get("plants"):
        plant_parts = []
        if isinstance(plants, dict):
            for zone, plant_list in plants.items():
                if isinstance(plant_list, list):
                    plant_parts.append(f"{zone}: {', '.join(plant_list)}")
                else:
                    plant_parts.append(f"{zone}: {plant_list}")
        elif isinstance(plants, list):
            plant_parts = plants
        if plant_parts:
            parts.append(f"Plants — {'; '.join(plant_parts)}.")

    if fish := specs.get("fish"):
        if isinstance(fish, list):
            parts.append(f"Fish: {', '.join(fish)}.")
        else:
            parts.append(f"Fish: {fish}.")

    if substrate := specs.get("substrate"):
        parts.append(f"Substrate: {substrate}.")

    if lighting := specs.get("lighting"):
        parts.append(f"Lighting: {lighting}.")

    if mood := specs.get("mood"):
        parts.append(f"Mood: {mood}.")

    if palette := specs.get("color_palette"):
        parts.append(f"Color palette: {palette}.")

    if details := specs.get("additional_details"):
        parts.append(details)

    parts.append("No text, watermarks, or labels in the image.")

    return " ".join(parts)


def extract_specs_json(text: str) -> dict | None:
    """Extract JSON specs block from assistant response text."""
    try:
        json_start = text.index("```json")
        json_end = text.index("```", json_start + 7)
        json_str = text[json_start + 7 : json_end].strip()
        return json.loads(json_str)
    except (ValueError, json.JSONDecodeError):
        return None
