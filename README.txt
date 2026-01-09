# Bajaj Broking Trading SDK Assignment

## Overview
This project is a simulated backend and wrapper SDK designed for the Bajaj Broking Campus Hiring assignment. It demonstrates a RESTful architecture for a trading platform where users can view financial instruments, place buy/sell orders, and manage their portfolios.

The solution consists of a FastAPI backend acting as the mock exchange and a Python SDK that abstracts HTTP calls for the client.

## Project Structure

* main.py: The server-side application built with FastAPI. It handles business logic, validation, and maintains the in-memory database.
* bajaj_sdk.py: The client-side Wrapper SDK. It encapsulates the API endpoints into easy-to-use Python methods.
* sdk_test.py: An integration test script that runs a full trading scenario (Buy, Sell, Portfolio Check, Error Handling) to demonstrate the SDK's capabilities.

## Prerequisites

* Python 3.8+
* pip (Python Package Installer)

## Setup & Installation

1. Clone or Download the repository containing the three files.
2. Install Dependencies:
   Open your terminal and run the following command to install the required libraries:
   
   pip install fastapi uvicorn requests pydantic

## How to Run

To see the system in action, you need to run the server in one terminal and the client script in another.

### Step 1: Start the Server
Open a terminal inside the project folder and run:

    uvicorn main:app --reload

* The server will start at http://127.0.0.1:8000
* Swagger UI: You can view the interactive API documentation at http://127.0.0.1:8000/docs

### Step 2: Run the Client SDK Test
Open a SECOND terminal window and run:

    python sdk_test.py

This script will:
1. Connect to the server.
2. Fetch available instruments.
3. Place a BUY order for RELIANCE.
4. Show updated portfolio holdings.
5. Place a SELL order.
6. Simulate an error (Invalid Symbol) to test exception handling.

## API Endpoints (main.py)

* GET /api/v1/instruments : List all tradable assets (RELIANCE, TCS, BAJFINANCE).
* POST /api/v1/orders     : Place a new BUY or SELL order (Market/Limit).
* GET /api/v1/orders/{id} : Check the status of a specific order.
* GET /api/v1/trades      : View history of executed trades.
* GET /api/v1/portfolio   : View current holdings and valuation.

## Assumptions & Design Decisions

1. In-Memory Database: Data is stored in a Python dictionary. All data (orders/trades) is lost when the main.py server stops.
2. Infinite Liquidity: The simulation acts as a Market Maker. If the price matches, the order is filled immediately (volume is not checked against an order book).
3. Authentication: Uses a mock Bearer token (mock-token). The server accepts requests but does not validate user identity for this demo.
4. Short Selling: The system allows selling only if you currently hold the stock in your portfolio.

## SDK Usage Example

If you want to use the SDK in your own script, import it as follows:

    from bajaj_sdk import BajajBrokingSDK

    client = BajajBrokingSDK()

    # Get Instruments
    print(client.get_instruments())

    # Place Order
    client.place_order(
        symbol="TCS",
        quantity=5,
        side="BUY",
        order_type="MARKET"
    )

## Troubleshooting

Error: ConnectionRefusedError or Max retries exceeded
* Cause: The main.py server is not running.
* Fix: Ensure you have the first terminal open and running "uvicorn main:app --reload" before running the test script.

Error: Module not found: fastapi
* Fix: Run "pip install fastapi uvicorn".