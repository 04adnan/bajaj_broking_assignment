from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel, Field, model_validator
from typing import List, Optional
from uuid import uuid4
from enum import Enum
from datetime import datetime

app = FastAPI(
    title="Bajaj Broking Mock Trading API",
    description="Simulated backend for trading workflows",
    version="1.0.0"
)

# --- ENUMS & MODELS ---

class OrderType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderStyle(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"

class OrderStatus(str, Enum):
    NEW = "NEW"
    PLACED = "PLACED"
    EXECUTED = "EXECUTED"
    CANCELLED = "CANCELLED"

class Instrument(BaseModel):
    symbol: str
    exchange: str
    instrumentType: str
    lastTradedPrice: float

class OrderRequest(BaseModel):
    symbol: str
    quantity: int = Field(..., gt=0, description="Must be greater than 0")
    price: Optional[float] = Field(None, description="Required for LIMIT orders")
    order_type: OrderType
    order_style: OrderStyle

    # --- THIS IS THE VALIDATION LOGIC ---
    @model_validator(mode='after')
    def check_price_for_limit_order(self):
        if self.order_style == OrderStyle.LIMIT:
            if self.price is None or self.price <= 0:
                raise ValueError('Price is mandatory and must be > 0 for LIMIT orders')
        return self

class OrderResponse(OrderRequest):
    orderId: str
    status: OrderStatus
    timestamp: datetime

class Trade(BaseModel):
    tradeId: str
    orderId: str
    symbol: str
    quantity: int
    executionPrice: float
    timestamp: datetime

class PortfolioItem(BaseModel):
    symbol: str
    quantity: int
    averagePrice: float
    currentValue: float

# --- IN-MEMORY DATABASE ---

db = {
    "instruments": [
        {"symbol": "RELIANCE", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 2400.0},
        {"symbol": "TCS", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 3500.0},
        {"symbol": "BAJFINANCE", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 7000.0}
    ],
    "orders": {},    # Map orderId -> OrderResponse
    "trades": [],    # List of Trades
    "portfolio": {}  # Map symbol -> PortfolioItem
}

# --- HELPER FUNCTIONS (SIMULATION LOGIC) ---

def execute_order_simulation(order: OrderResponse):
    """
    Simulates immediate execution for MARKET orders.
    Updates Portfolio and Trade history.
    """
    current_price = 0
    # Find current price
    for inst in db["instruments"]:
        if inst["symbol"] == order.symbol:
            current_price = inst["lastTradedPrice"]
            break
    
    if current_price == 0:
        return # Symbol not found

    # Simulation: Market orders execute immediately
    # Limit orders execute if price condition met (simplified: always execute for demo if price matches)
    is_executable = False
    execution_price = 0.0

    if order.order_style == OrderStyle.MARKET:
        execution_price = current_price
        is_executable = True
    elif order.order_style == OrderStyle.LIMIT:
        if order.order_type == OrderType.BUY and order.price >= current_price:
            execution_price = order.price
            is_executable = True
        elif order.order_type == OrderType.SELL and order.price <= current_price:
            execution_price = order.price
            is_executable = True
    
    if is_executable:
        # 1. Update Order Status
        order.status = OrderStatus.EXECUTED
        
        # 2. Create Trade Record
        trade = Trade(
            tradeId=str(uuid4()),
            orderId=order.orderId,
            symbol=order.symbol,
            quantity=order.quantity,
            executionPrice=execution_price,
            timestamp=datetime.now()
        )
        db["trades"].append(trade)

        # 3. Update Portfolio
        pf = db["portfolio"].get(order.symbol)
        
        if order.order_type == OrderType.BUY:
            if pf:
                # Weighted Average Price Calculation
                total_cost = (pf.quantity * pf.averagePrice) + (order.quantity * execution_price)
                total_qty = pf.quantity + order.quantity
                pf.averagePrice = total_cost / total_qty
                pf.quantity = total_qty
                pf.currentValue = total_qty * current_price
            else:
                db["portfolio"][order.symbol] = PortfolioItem(
                    symbol=order.symbol,
                    quantity=order.quantity,
                    averagePrice=execution_price,
                    currentValue=order.quantity * current_price
                )
        elif order.order_type == OrderType.SELL:
            if pf:
                if pf.quantity >= order.quantity:
                    pf.quantity -= order.quantity
                    pf.currentValue = pf.quantity * current_price
                    if pf.quantity == 0:
                        del db["portfolio"][order.symbol]
                else:
                    # In a real system, you would reject the order before this point
                    pass

# --- API ENDPOINTS ---

@app.get("/api/v1/instruments", response_model=List[Instrument])
def get_instruments():
    return db["instruments"]

@app.post("/api/v1/orders", response_model=OrderResponse, status_code=201)
def place_order(order_req: OrderRequest):
    # Validate Symbol
    valid_symbols = [i["symbol"] for i in db["instruments"]]
    if order_req.symbol not in valid_symbols:
        raise HTTPException(status_code=400, detail="Invalid Symbol")

    # model_dump() is the new .dict() in Pydantic V2
    new_order = OrderResponse(
        **order_req.model_dump(),
        orderId=str(uuid4()),
        status=OrderStatus.NEW,
        timestamp=datetime.now()
    )
    
    # Simulate "Placing" at exchange
    new_order.status = OrderStatus.PLACED
    db["orders"][new_order.orderId] = new_order
    
    # Run Execution Simulation (Bonus requirement)
    execute_order_simulation(new_order)
    
    return new_order

@app.get("/api/v1/orders/{order_id}", response_model=OrderResponse)
def get_order_status(order_id: str):
    order = db["orders"].get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/api/v1/trades", response_model=List[Trade])
def get_trades():
    return db["trades"]

@app.get("/api/v1/portfolio", response_model=List[PortfolioItem])
def get_portfolio():
    # Recalculate current values based on latest prices
    current_prices = {i["symbol"]: i["lastTradedPrice"] for i in db["instruments"]}
    portfolio_list = []
    
    for symbol, item in db["portfolio"].items():
        if symbol in current_prices:
            item.currentValue = item.quantity * current_prices[symbol]
        portfolio_list.append(item)
        
    return portfolio_list