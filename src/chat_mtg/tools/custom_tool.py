# Import the card info function from your scryfall_api module
from chat_mtg.tools.scryfall_api import get_card_info
from typing import Dict, List
from crewai.tools import tool

@tool("Scryfall API Card Search")
def card_search_tool(card: str) -> str:
    """This tool finds Magic: The Gathering card information using the Scryfall API."""
    # Tool logic here
    card_info = get_card_info(card)
    if not card_info:
            return f"No card found for '{card}'."
    # Format the card info as a readable string
    info = [
            f"Name: {card_info.get('name', 'N/A')}",
            f"Mana Cost: {card_info.get('mana_cost', 'N/A')}",
            f"Type Line: {card_info.get('type_line', 'N/A')}",
            f"Oracle Text: {card_info.get('oracle_text', 'N/A')}",
            f"Power: {card_info.get('power', 'N/A')}",
            f"Toughness: {card_info.get('toughness', 'N/A')}",
            f"Rarity: {card_info.get('rarity', 'N/A')}",
            f"Rulings: {card_info.get('rulings', 'N/A')}",
        ]
    return "\n".join(info)
