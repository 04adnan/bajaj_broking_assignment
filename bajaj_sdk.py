import requests
from enum import Enum
from typing import List, Dict, Any, Optional

class BajajBrokingSDK:
    """
    A Python Wrapper SDK for the Bajaj Broking Trading API.
    """

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        # Authentication header placeholder (as per requirements)
        self.headers = {"Authorization": "Bearer mock-token"}

    def _handle_response(self, response):
        if response.status_code in [200, 201]:
            return response.json()
        else:
            raise Exception(f"API Error {response.status_code}: {response.text}")

    def get_instruments(self) -> List[Dict]:
        """Fetch list of tradable instruments."""
        endpoint = f"{self.base_url}/api/v1/instruments"
        resp = requests.get(endpoint, headers=self.headers)
        return self._handle_response(resp)

    def place_order(self, symbol: str, quantity: int, side: str, 
                    order_type: str = "MARKET", price: Optional[float] = None) -> Dict:
        """
        Place a Buy or Sell order.
        
        Args:
            symbol (str): e.g., "RELIANCE"
            quantity (int): > 0
            side (str): "BUY" or "SELL"
            order_type (str): "MARKET" or "LIMIT"
            price (float, optional): Required if order_type is LIMIT
        """
        payload = {
            "symbol": symbol,
            "quantity": quantity,
            "order_type": side.upper(),
            "order_style": order_type.upper(),
            "price": price
        }
        
        endpoint = f"{self.base_url}/api/v1/orders"
        resp = requests.post(endpoint, json=payload, headers=self.headers)
        return self._handle_response(resp)

    def get_order_status(self, order_id: str) -> Dict:
        """Fetch status of a specific order."""
        endpoint = f"{self.base_url}/api/v1/orders/{order_id}"
        resp = requests.get(endpoint, headers=self.headers)
        return self._handle_response(resp)

    def get_trades(self) -> List[Dict]:
        """Fetch executed trade history."""
        endpoint = f"{self.base_url}/api/v1/trades"
        resp = requests.get(endpoint, headers=self.headers)
        return self._handle_response(resp)

    def get_portfolio(self) -> List[Dict]:
        """Fetch current holdings."""
        endpoint = f"{self.base_url}/api/v1/portfolio"
        resp = requests.get(endpoint, headers=self.headers)
        return self._handle_response(resp)