# La Maison • Restaurant POS 🍽️

A modern, desktop-based Point of Sale (POS) application for a fictional restaurant called "La Maison". Built entirely in Python using the `tkinter` library, this application features a sleek dark-themed Graphical User Interface (GUI), real-time cart management, a dynamic discount system, and simulated payment processing.

---

## 🌟 Features

* **Interactive Menu Catalog**: Browse items with rich text and emojis.
* **Category Filtering**: Quickly sort items by Starters, Mains, Sides, Drinks, or Desserts.
* **Live Search**: Filter menu items in real-time using the search bar.
* **Dynamic Cart Management**: 
  * Add, remove, and adjust the quantity of items.
  * Real-time subtotal calculation.
  * Clear cart functionality.
* **Smart Checkout System**:
  * Enter discount codes for percentage or flat-rate savings.
  * Choose between Cash or Card payment methods.
  * Exact change calculation for cash payments.
* **Digital Receipts**: Automatically generates a formatted digital receipt upon successful payment.

---

## 🏗️ Architecture & Design Patterns

The codebase is structured using clean Object-Oriented Programming (OOP) principles and utilizes several software design patterns:

* **Composition Pattern**: The `Order` class manages a collection of `OrderItem` instances, which in turn wrap the core `MenuItem` data.
* **Strategy Pattern**: Discount calculations are handled via the `DiscountStrategy` abstract base class. Concrete implementations include `PercentageDiscount`, `FlatDiscount`, and `BuyOneGetOneDiscount`.
* **Polymorphism**: Payment processing uses an abstract `Payment` class, allowing the system to easily switch between `CashPayment` and `CardPayment` logic.

---

## 🎟️ Active Discount Codes

You can test the checkout system using the following built-in promo codes:

* **SAVE10**: 10% off the total order.
* **SAVE20**: 20% off the total order.
* **FLAT5**: $5.00 off the total order.
* **FLAT15**: $15.00 off the total order.
* **WELCOME**: 15% off the total order.
* **BOGO**: 50% off the cheapest item in the cart.

---

## 🚀 How to Run

### Prerequisites
This application uses Python's standard GUI library and requires no external third-party dependencies (no need for `pip install`).
* Python 3.7 or higher installed on your system. 

### Execution
1. Save the code to a file named `restaurant.py`.
2. Open your terminal or command prompt.
3. Navigate to the directory containing the file.
4. Run the script using the following command:

```bash
python restaurant.py
