import scrython
import requests
import aiohttp
import asyncio

def get_card_info(card_name):
    """
    Fetches card information from Scryfall API using the scrython library.

    Args:
        card_name (str): The name of the card to fetch information for.
    Returns:
        dict: A dictionary containing card information if found, else None.
    """
    try:
        card = scrython.cards.Named(fuzzy=card_name)
        return {
            "name": card.name(),
            "mana_cost": card.mana_cost(),
            "type_line": card.type_line(),
            "oracle_text": card.oracle_text(),
            "power": card.power(),
            "toughness": card.toughness(),
            "rarity": card.rarity(),
            # "rulings": get_https_content(card.rulings_uri()).json()['data'] if card.rulings_uri() else [],
        }
    except scrython.ScryfallError as e:
        print(f"Error fetching card '{card_name}': {e}")
        return None
    
async def async_get_card_info(card_name):
    """
    Asynchronously fetches card information from Scryfall API using aiohttp.

    Args:
        card_name (str): The name of the card to fetch information for.
    Returns:
        dict: A dictionary containing card information if found, else None.
    """
    url = f"https://api.scryfall.com/cards/named?fuzzy={card_name}"
    await asyncio.sleep(0.075)
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    rulings = []
                    rulings_uri = data.get("rulings_uri")
                    if rulings_uri:
                        async with session.get(rulings_uri) as rulings_response:
                            if rulings_response.status == 200:
                                rulings_data = await rulings_response.json()
                                rulings = rulings_data.get("data", [])
                    return {
                        "name": data.get("name"),
                        "mana_cost": data.get("mana_cost"),
                        "type_line": data.get("type_line"),
                        "oracle_text": data.get("oracle_text"),
                        "power": data.get("power"),
                        "toughness": data.get("toughness"),
                        "rarity": data.get("rarity"),
                        "rulings": rulings,
                    }
                else:
                    print(f"Error fetching card '{card_name}': HTTP {response.status}")
                    return None
        except aiohttp.ClientError as e:
            print(f"Error fetching card '{card_name}': {e}")
            return None

def get_https_content(url):
    """
    Fetches the content from an HTTPS address.

    Args:
        url (str): The HTTPS URL to fetch content from.
    Returns:
        str: The content of the response if successful, else None.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching content from '{url}': {e}")
        return None
    
def get_card_list(list_of_names):
    """
    Fetches information for a list of card names.

    Args:
        list_of_names (list): A list of card names to fetch information for.
    Returns:
        list: A list of dictionaries containing card information.
    """
    card_info_list = []
    for name in list_of_names:
        card_info = get_card_info(name)
        if card_info:
            card_info_list.append(card_info)
    return card_info_list