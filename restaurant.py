import tkinter as tk
from tkinter import ttk, messagebox
from abc import ABC, abstractmethod
from typing import List, Optional
import datetime

BG        = "#0E0C0A"
SURFACE   = "#1A1714"
CARD      = "#242018"
BORDER    = "#3A3328"
ACCENT    = "#E8A83E"                      
ACCENT2   = "#C0392B"                        
TEXT      = "#F0EAE0"
MUTED     = "#8A7F72"
SUCCESS   = "#4CAF79"
WHITE     = "#FFFFFF"

FT = ("Georgia",  26, "bold")
FH = ("Georgia",  14, "bold")
FS = ("Helvetica", 10)
FM = ("Courier",   10)
FB = ("Helvetica", 10, "bold")

def se(w):                                              
    w.configure(bg=CARD, fg=TEXT, insertbackground=ACCENT,
                relief="flat", highlightthickness=1,
                highlightbackground=BORDER, highlightcolor=ACCENT,
                font=FS, bd=0)

def sbtn(parent, text, cmd, color=ACCENT, fg=BG, **kw):
    b = tk.Button(parent, text=text, command=cmd,
                  bg=color, fg=fg, activebackground=color,
                  activeforeground=fg, relief="flat", cursor="hand2",
                  font=("Helvetica", 10, "bold"), padx=14, pady=9, **kw)
    def _li(e): b.config(bg=_lt(color))
    def _lo(e): b.config(bg=color)
    b.bind("<Enter>", _li); b.bind("<Leave>", _lo)
    return b

def _lt(h):
    r=min(255,int(h[1:3],16)+30); g=min(255,int(h[3:5],16)+30); b=min(255,int(h[5:7],16)+30)
    return f"#{r:02x}{g:02x}{b:02x}"

def sep(parent):
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", pady=6)



class MenuItem:
    """Represents a single item on the restaurant menu."""
    def __init__(self, name: str, price: float, category: str, emoji: str = "🍽"):
        self.name     = name
        self.price    = price
        self.category = category
        self.emoji    = emoji

    def __repr__(self):
        return f"MenuItem({self.name}, ${self.price:.2f})"


class OrderItem:
    """A MenuItem + quantity in an Order (Composition node)."""
    def __init__(self, menu_item: MenuItem, qty: int = 1):
        self.menu_item = menu_item
        self.qty       = qty

    @property
    def subtotal(self) -> float:
        return self.menu_item.price * self.qty


class Order:
    """Aggregates multiple OrderItems — Composition pattern."""
    def __init__(self):
        self._items: List[OrderItem] = []

    @property
    def items(self) -> List[OrderItem]:
        return list(self._items)

    def add(self, menu_item: MenuItem) -> None:
        for oi in self._items:
            if oi.menu_item is menu_item:
                oi.qty += 1
                return
        self._items.append(OrderItem(menu_item))

    def remove_one(self, menu_item: MenuItem) -> None:
        for oi in self._items:
            if oi.menu_item is menu_item:
                if oi.qty > 1:
                    oi.qty -= 1
                else:
                    self._items.remove(oi)
                return

    def clear(self) -> None:
        self._items.clear()

    def calculate_total(self) -> float:
        return sum(oi.subtotal for oi in self._items)

    def item_count(self) -> int:
        return sum(oi.qty for oi in self._items)



class DiscountStrategy(ABC):
    @abstractmethod
    def apply(self, total: float) -> float:
        """Return the discount amount (not the new total)."""
        pass

    @abstractmethod
    def description(self) -> str:
        pass


class NoDiscount(DiscountStrategy):
    def apply(self, total: float) -> float: return 0.0
    def description(self) -> str: return "No discount"


class PercentageDiscount(DiscountStrategy):
    def __init__(self, pct: float, label: str = ""):
        self._pct   = pct
        self._label = label or f"{pct:.0f}% off"

    def apply(self, total: float) -> float:
        return round(total * self._pct / 100, 2)

    def description(self) -> str:
        return self._label


class FlatDiscount(DiscountStrategy):
    def __init__(self, amount: float, label: str = ""):
        self._amt   = amount
        self._label = label or f"${amount:.2f} off"

    def apply(self, total: float) -> float:
        return min(self._amt, total)

    def description(self) -> str:
        return self._label


class BuyOneGetOneDiscount(DiscountStrategy):
    """50 % off the cheapest item in the order."""
    def apply(self, total: float) -> float:
        return 0.0                                           

    def description(self) -> str:
        return "Buy 1 Get 1 (cheapest 50% off)"


DISCOUNT_CODES: dict[str, DiscountStrategy] = {
    "SAVE10":   PercentageDiscount(10,  "10% off  (SAVE10)"),
    "SAVE20":   PercentageDiscount(20,  "20% off  (SAVE20)"),
    "FLAT5":    FlatDiscount(5.00,      "$5.00 off (FLAT5)"),
    "FLAT15":   FlatDiscount(15.00,     "$15.00 off (FLAT15)"),
    "BOGO":     BuyOneGetOneDiscount(),
    "WELCOME":  PercentageDiscount(15,  "15% Welcome discount"),
}



class Payment(ABC):
    @abstractmethod
    def process(self, amount: float) -> tuple[bool, str]:
        """Returns (success, receipt_line)."""
        pass

    @abstractmethod
    def label(self) -> str:
        pass


class CashPayment(Payment):
    def __init__(self, tendered: float):
        self._tendered = tendered

    def process(self, amount: float) -> tuple[bool, str]:
        change = round(self._tendered - amount, 2)
        if change < 0:
            return False, f"Insufficient cash (short ${-change:.2f})"
        return True, f"Cash tendered: ${self._tendered:.2f} | Change: ${change:.2f}"

    def label(self) -> str: return "Cash"


class CardPayment(Payment):
    def __init__(self, last4: str, card_type: str = "VISA"):
        self._last4     = last4
        self._card_type = card_type

    def process(self, amount: float) -> tuple[bool, str]:
        return True, f"{self._card_type} •••• {self._last4} charged ${amount:.2f}"

    def label(self) -> str: return f"{self._card_type} ••{self._last4}"



MENU: List[MenuItem] = [
    MenuItem("Garlic Bread",      3.50,  "Starters",  "🥖"),
    MenuItem("Soup of the Day",   5.00,  "Starters",  "🍲"),
    MenuItem("Caesar Salad",      7.50,  "Starters",  "🥗"),
    MenuItem("Bruschetta",        6.00,  "Starters",  "🍅"),
    MenuItem("Beef Burger",       13.50, "Mains",     "🍔"),
    MenuItem("Grilled Salmon",    17.00, "Mains",     "🐟"),
    MenuItem("Margherita Pizza",  12.50, "Mains",     "🍕"),
    MenuItem("Pasta Carbonara",   14.00, "Mains",     "🍝"),
    MenuItem("Chicken Tikka",     15.00, "Mains",     "🍛"),
    MenuItem("Ribeye Steak",      28.00, "Mains",     "🥩"),
    MenuItem("French Fries",      4.00,  "Sides",     "🍟"),
    MenuItem("Onion Rings",       4.50,  "Sides",     "🧅"),
    MenuItem("Coleslaw",          3.00,  "Sides",     "🥬"),
    MenuItem("Sweet Potato",      5.00,  "Sides",     "🍠"),
    MenuItem("Soft Drink",        2.50,  "Drinks",    "🥤"),
    MenuItem("Fresh Juice",       4.00,  "Drinks",    "🍹"),
    MenuItem("Coffee",            3.50,  "Drinks",    "☕"),
    MenuItem("Sparkling Water",   2.00,  "Drinks",    "💧"),
    MenuItem("Chocolate Cake",    6.50,  "Desserts",  "🍰"),
    MenuItem("Ice Cream",         5.00,  "Desserts",  "🍨"),
    MenuItem("Crème Brûlée",      7.00,  "Desserts",  "🍮"),
    MenuItem("Tiramisu",          6.00,  "Desserts",  "☕"),
]

CATEGORIES = ["All", "Starters", "Mains", "Sides", "Drinks", "Desserts"]



class RestaurantApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("La Maison  •  Restaurant POS")
        self.geometry("1100x700")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.order = Order()
        self._active_cat = tk.StringVar(value="All")
        self._build()

    def _build(self):
        bar = tk.Frame(self, bg=SURFACE, height=58)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        tk.Label(bar, text="✦ La Maison", font=("Georgia",18,"bold"),
                 bg=SURFACE, fg=ACCENT).pack(side="left", padx=22, pady=10)
        self._time_lbl = tk.Label(bar, text="", font=FM, bg=SURFACE, fg=MUTED)
        self._time_lbl.pack(side="right", padx=20)
        self._tick()

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)

        left = tk.Frame(body, bg=BG, width=680)
        left.pack(side="left", fill="both", expand=True)
        left.pack_propagate(False)
        self._build_menu_panel(left)

        right = tk.Frame(body, bg=SURFACE, width=320)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        self._build_cart_panel(right)

    def _tick(self):
        self._time_lbl.config(text=datetime.datetime.now().strftime("%a %d %b   %H:%M:%S"))
        self.after(1000, self._tick)

    def _build_menu_panel(self, parent):
        cat_bar = tk.Frame(parent, bg=SURFACE, height=46)
        cat_bar.pack(fill="x")
        cat_bar.pack_propagate(False)

        self._cat_btns = {}
        for cat in CATEGORIES:
            b = tk.Button(cat_bar, text=cat, relief="flat", cursor="hand2",
                          font=FB, padx=12, pady=8,
                          command=lambda c=cat: self._filter(c))
            b.pack(side="left", padx=2, pady=4)
            self._cat_btns[cat] = b
        self._highlight_cat("All")

        sf = tk.Frame(parent, bg=BG, pady=8)
        sf.pack(fill="x", padx=16)
        tk.Label(sf, text="🔍", bg=BG, fg=MUTED, font=FS).pack(side="left")
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._refresh_grid())
        se_entry = tk.Entry(sf, textvariable=self._search_var, width=30)
        se(se_entry)
        se_entry.pack(side="left", ipady=5, padx=4, fill="x", expand=True)

        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        vsb    = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True, padx=8)

        self._grid_frame = tk.Frame(canvas, bg=BG)
        self._grid_win   = canvas.create_window((0,0), window=self._grid_frame, anchor="nw")
        self._grid_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
            lambda e: canvas.itemconfig(self._grid_win, width=e.width))
        canvas.bind_all("<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self._canvas = canvas
        self._refresh_grid()

    def _filter(self, cat: str):
        self._active_cat.set(cat)
        self._highlight_cat(cat)
        self._refresh_grid()

    def _highlight_cat(self, cat: str):
        for c, b in self._cat_btns.items():
            if c == cat:
                b.config(bg=ACCENT, fg=BG)
            else:
                b.config(bg=SURFACE, fg=MUTED,
                         activebackground=BORDER, activeforeground=TEXT)

    def _refresh_grid(self):
        for w in self._grid_frame.winfo_children():
            w.destroy()
        cat  = self._active_cat.get()
        q    = self._search_var.get().lower().strip()
        items = [m for m in MENU
                 if (cat == "All" or m.category == cat)
                 and (not q or q in m.name.lower())]
        cols = 3
        for idx, item in enumerate(items):
            r, c = divmod(idx, cols)
            self._make_menu_card(self._grid_frame, item).grid(
                row=r, column=c, padx=8, pady=8, sticky="nsew")
        for c in range(cols):
            self._grid_frame.columnconfigure(c, weight=1)

    def _make_menu_card(self, parent, item: MenuItem):
        card = tk.Frame(parent, bg=CARD, cursor="hand2",
                        highlightthickness=1, highlightbackground=BORDER)

        tk.Label(card, text=item.emoji, font=("Helvetica",28),
                 bg=CARD, fg=TEXT).pack(pady=(14,4))
        tk.Label(card, text=item.name, font=("Georgia",11,"bold"),
                 bg=CARD, fg=TEXT, wraplength=140).pack()
        tk.Label(card, text=f"${item.price:.2f}", font=("Helvetica",12,"bold"),
                 bg=CARD, fg=ACCENT).pack(pady=(2,10))

        add_btn = tk.Button(card, text="+ Add", font=FB, relief="flat",
                            bg=ACCENT, fg=BG, cursor="hand2", pady=5,
                            command=lambda: self._add_item(item))
        add_btn.pack(fill="x", padx=12, pady=(0,12))

        for w in (card, add_btn):
            w.bind("<Enter>", lambda e, c=card: c.config(highlightbackground=ACCENT))
            w.bind("<Leave>", lambda e, c=card: c.config(highlightbackground=BORDER))
        return card

    def _add_item(self, item: MenuItem):
        self.order.add(item)
        self._refresh_cart()

    def _build_cart_panel(self, parent):
        hdr = tk.Frame(parent, bg=SURFACE, padx=18, pady=14)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🛒  Your Order", font=FH, bg=SURFACE, fg=TEXT).pack(side="left")
        self._count_lbl = tk.Label(hdr, text="0 items", font=FS, bg=SURFACE, fg=MUTED)
        self._count_lbl.pack(side="right")

        sep(parent)

        self._cart_frame_outer = tk.Frame(parent, bg=SURFACE)
        self._cart_frame_outer.pack(fill="both", expand=True, padx=14)

        self._cart_canvas = tk.Canvas(self._cart_frame_outer, bg=SURFACE,
                                      highlightthickness=0)
        cart_vsb = ttk.Scrollbar(self._cart_frame_outer, orient="vertical",
                                  command=self._cart_canvas.yview)
        self._cart_canvas.configure(yscrollcommand=cart_vsb.set)
        cart_vsb.pack(side="right", fill="y")
        self._cart_canvas.pack(side="left", fill="both", expand=True)

        self._cart_inner = tk.Frame(self._cart_canvas, bg=SURFACE)
        self._cart_win = self._cart_canvas.create_window((0,0),
                            window=self._cart_inner, anchor="nw")
        self._cart_inner.bind("<Configure>",
            lambda e: self._cart_canvas.configure(
                scrollregion=self._cart_canvas.bbox("all")))
        self._cart_canvas.bind("<Configure>",
            lambda e: self._cart_canvas.itemconfig(self._cart_win, width=e.width))

        ftr = tk.Frame(parent, bg=SURFACE, padx=18, pady=14)
        ftr.pack(fill="x", side="bottom")

        sep(ftr)

        row = tk.Frame(ftr, bg=SURFACE)
        row.pack(fill="x")
        tk.Label(row, text="SUBTOTAL", font=("Helvetica",9,"bold"),
                 bg=SURFACE, fg=MUTED).pack(side="left")
        self._total_lbl = tk.Label(row, text="$0.00", font=("Georgia",18,"bold"),
                                   bg=SURFACE, fg=ACCENT)
        self._total_lbl.pack(side="right")

        btn_row = tk.Frame(ftr, bg=SURFACE)
        btn_row.pack(fill="x", pady=(10,0))
        sbtn(btn_row, "🗑 Clear", self._clear_order, color=BORDER, fg=MUTED).pack(
            side="left", fill="x", expand=True, padx=(0,4))
        sbtn(btn_row, "Checkout  →", self._checkout, color=ACCENT2, fg=WHITE).pack(
            side="right", fill="x", expand=True, padx=(4,0))

        self._refresh_cart()

    def _refresh_cart(self):
        for w in self._cart_inner.winfo_children():
            w.destroy()

        if not self.order.items:
            tk.Label(self._cart_inner, text="Add items to start\nyour order",
                     font=FS, bg=SURFACE, fg=MUTED, justify="center").pack(pady=40)
        else:
            for oi in self.order.items:
                self._make_cart_row(self._cart_inner, oi)

        total = self.order.calculate_total()
        self._total_lbl.config(text=f"${total:.2f}")
        self._count_lbl.config(text=f"{self.order.item_count()} item{'s' if self.order.item_count()!=1 else ''}")

    def _make_cart_row(self, parent, oi: OrderItem):
        row = tk.Frame(parent, bg=SURFACE)
        row.pack(fill="x", pady=3)

        tk.Label(row, text=f"{oi.menu_item.emoji} {oi.menu_item.name}",
                 font=FS, bg=SURFACE, fg=TEXT, anchor="w", wraplength=140).grid(
                 row=0, column=0, sticky="w")
        tk.Label(row, text=f"${oi.subtotal:.2f}", font=("Helvetica",10,"bold"),
                 bg=SURFACE, fg=ACCENT).grid(row=0, column=2, sticky="e")

        ctrl = tk.Frame(row, bg=SURFACE)
        ctrl.grid(row=1, column=0, columnspan=3, sticky="w", pady=2)
        tk.Button(ctrl, text="−", font=FB, bg=CARD, fg=TEXT,
                  relief="flat", cursor="hand2", width=2,
                  command=lambda i=oi.menu_item: self._remove_item(i)).pack(side="left")
        tk.Label(ctrl, text=f"  {oi.qty}  ", font=FM, bg=SURFACE, fg=TEXT).pack(side="left")
        tk.Button(ctrl, text="+", font=FB, bg=CARD, fg=TEXT,
                  relief="flat", cursor="hand2", width=2,
                  command=lambda i=oi.menu_item: self._add_item(i)).pack(side="left")
        tk.Label(ctrl, text=f"@ ${oi.menu_item.price:.2f} ea",
                 font=("Helvetica",8), bg=SURFACE, fg=MUTED).pack(side="left", padx=6)

        row.columnconfigure(0, weight=1)
        sep(parent)

    def _remove_item(self, item: MenuItem):
        self.order.remove_one(item)
        self._refresh_cart()

    def _clear_order(self):
        if not self.order.items:
            return
        if messagebox.askyesno("Clear Order", "Remove all items from your order?",
                               parent=self):
            self.order.clear()
            self._refresh_cart()

    def _checkout(self):
        if not self.order.items:
            messagebox.showwarning("Empty Order", "Please add items before checking out.",
                                   parent=self)
            return
        CheckoutWindow(self, self.order)



class CheckoutWindow(tk.Toplevel):
    def __init__(self, app: RestaurantApp, order: Order):
        super().__init__(app)
        self.app   = app
        self.order = order
        self.title("La Maison  •  Checkout")
        self.geometry("520x680")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.grab_set()
        self.transient(app)

        self._discount: DiscountStrategy = NoDiscount()
        self._payment_method = tk.StringVar(value="cash")
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=SURFACE, padx=24, pady=16)
        hdr.pack(fill="x")
        tk.Label(hdr, text="✦ Checkout", font=("Georgia",18,"bold"),
                 bg=SURFACE, fg=ACCENT).pack(side="left")
        tk.Label(hdr, text=f"{self.order.item_count()} items",
                 font=FS, bg=SURFACE, fg=MUTED).pack(side="right")

        body = tk.Frame(self, bg=BG, padx=24, pady=16)
        body.pack(fill="both", expand=True)

        tk.Label(body, text="ORDER SUMMARY", font=("Helvetica",8,"bold"),
                 bg=BG, fg=MUTED).pack(anchor="w")
        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=4)

        for oi in self.order.items:
            r = tk.Frame(body, bg=BG)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=f"{oi.menu_item.emoji} {oi.qty}×  {oi.menu_item.name}",
                     font=FS, bg=BG, fg=TEXT).pack(side="left")
            tk.Label(r, text=f"${oi.subtotal:.2f}",
                     font=("Helvetica",10,"bold"), bg=BG, fg=TEXT).pack(side="right")

        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=(8,4))

        sr = tk.Frame(body, bg=BG)
        sr.pack(fill="x")
        tk.Label(sr, text="Subtotal", font=FS, bg=BG, fg=MUTED).pack(side="left")
        tk.Label(sr, text=f"${self.order.calculate_total():.2f}",
                 font=FS, bg=BG, fg=TEXT).pack(side="right")

        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=(14,6))
        tk.Label(body, text="DISCOUNT CODE", font=("Helvetica",8,"bold"),
                 bg=BG, fg=MUTED).pack(anchor="w")
        dc_row = tk.Frame(body, bg=BG, pady=6)
        dc_row.pack(fill="x")
        self._code_var = tk.StringVar()
        code_e = tk.Entry(dc_row, textvariable=self._code_var, width=18)
        se(code_e)
        code_e.pack(side="left", ipady=6, padx=(0,8))
        sbtn(dc_row, "Apply", self._apply_code, color=BORDER, fg=TEXT).pack(side="left")
        hint_codes = "  Try: " + "  •  ".join(DISCOUNT_CODES.keys())
        tk.Label(body, text=hint_codes, font=("Helvetica",8),
                 bg=BG, fg=MUTED).pack(anchor="w")
        self._discount_lbl = tk.Label(body, text="", font=("Helvetica",10,"bold"),
                                      bg=BG, fg=SUCCESS)
        self._discount_lbl.pack(anchor="w", pady=(4,0))

        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=(14,6))
        tk.Label(body, text="PAYMENT METHOD", font=("Helvetica",8,"bold"),
                 bg=BG, fg=MUTED).pack(anchor="w")

        pm_frame = tk.Frame(body, bg=BG, pady=6)
        pm_frame.pack(fill="x")
        for val, label, ico in [("cash","Cash","💵"),("card","Card","💳")]:
            rb = tk.Radiobutton(pm_frame, text=f" {ico}  {label}",
                                variable=self._payment_method, value=val,
                                bg=BG, fg=TEXT, selectcolor=CARD,
                                activebackground=BG, activeforeground=ACCENT,
                                font=("Helvetica",11), cursor="hand2",
                                command=self._on_payment_change)
            rb.pack(side="left", padx=16)

        self._extra_frame = tk.Frame(body, bg=BG)
        self._extra_frame.pack(fill="x", pady=4)
        self._on_payment_change()

        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=(14,6))
        tot_row = tk.Frame(body, bg=BG)
        tot_row.pack(fill="x")
        tk.Label(tot_row, text="TOTAL DUE", font=("Helvetica",10,"bold"),
                 bg=BG, fg=MUTED).pack(side="left")
        self._grand_lbl = tk.Label(tot_row, text="", font=("Georgia",24,"bold"),
                                   bg=BG, fg=ACCENT)
        self._grand_lbl.pack(side="right")
        self._update_total()

        sbtn(body, "  ✓  Confirm & Pay  →", self._process,
             color=ACCENT2, fg=WHITE).pack(fill="x", pady=(18,0))


    def _on_payment_change(self):
        for w in self._extra_frame.winfo_children():
            w.destroy()
        if self._payment_method.get() == "cash":
            tk.Label(self._extra_frame, text="Cash Tendered ($)",
                     font=FS, bg=BG, fg=MUTED).pack(anchor="w")
            self._cash_var = tk.StringVar()
            e = tk.Entry(self._extra_frame, textvariable=self._cash_var, width=16)
            se(e); e.pack(anchor="w", ipady=5, pady=2)
        else:
            tk.Label(self._extra_frame, text="Card Last 4 Digits",
                     font=FS, bg=BG, fg=MUTED).pack(anchor="w")
            self._card_var = tk.StringVar()
            e = tk.Entry(self._extra_frame, textvariable=self._card_var, width=10)
            se(e); e.pack(anchor="w", ipady=5, pady=2)

    def _apply_code(self):
        code = self._code_var.get().strip().upper()
        strat = DISCOUNT_CODES.get(code)
        if not strat:
            self._discount_lbl.config(text="✗  Invalid code.", fg=ACCENT2)
            self._discount = NoDiscount()
        else:
            self._discount = strat
            self._discount_lbl.config(
                text=f"✓  {strat.description()} applied!", fg=SUCCESS)
        self._update_total()

    def _calc_discount(self) -> float:
        sub = self.order.calculate_total()
        if isinstance(self._discount, BuyOneGetOneDiscount):
            prices = sorted(
                [oi.menu_item.price for oi in self.order.items for _ in range(oi.qty)])
            return round(prices[0] * 0.5, 2) if prices else 0.0
        return self._discount.apply(sub)

    def _update_total(self):
        sub  = self.order.calculate_total()
        disc = self._calc_discount()
        grand = max(0.0, sub - disc)
        self._grand_lbl.config(text=f"${grand:.2f}")

    def _process(self):
        sub   = self.order.calculate_total()
        disc  = self._calc_discount()
        grand = round(max(0.0, sub - disc), 2)

        if self._payment_method.get() == "cash":
            raw = getattr(self, "_cash_var", tk.StringVar()).get().strip()
            try:
                tendered = float(raw)
            except ValueError:
                messagebox.showerror("Invalid Input",
                    "Please enter the cash amount tendered.", parent=self); return
            payment: Payment = CashPayment(tendered)
        else:
            last4 = getattr(self, "_card_var", tk.StringVar()).get().strip()
            if not (last4.isdigit() and len(last4) == 4):
                messagebox.showerror("Invalid Input",
                    "Please enter the last 4 digits of your card.", parent=self); return
            payment = CardPayment(last4)

        ok, receipt_line = payment.process(grand)
        if not ok:
            messagebox.showerror("Payment Failed", receipt_line, parent=self)
            return

        self._show_receipt(sub, disc, grand, receipt_line)

    def _show_receipt(self, sub, disc, grand, pay_line):
        rec = tk.Toplevel(self)
        rec.title("Receipt")
        rec.geometry("420x560")
        rec.resizable(False, False)
        rec.configure(bg=BG)
        rec.grab_set()

        f = tk.Frame(rec, bg=BG, padx=30, pady=24)
        f.pack(fill="both", expand=True)

        tk.Label(f, text="✦ La Maison", font=("Georgia",20,"bold"),
                 bg=BG, fg=ACCENT).pack()
        tk.Label(f, text=datetime.datetime.now().strftime("%d %b %Y  %H:%M"),
                 font=FM, bg=BG, fg=MUTED).pack(pady=(2,12))
        tk.Frame(f, bg=BORDER, height=1).pack(fill="x")

        for oi in self.order.items:
            r = tk.Frame(f, bg=BG); r.pack(fill="x", pady=2)
            tk.Label(r, text=f"{oi.qty}×  {oi.menu_item.name}",
                     font=FS, bg=BG, fg=TEXT).pack(side="left")
            tk.Label(r, text=f"${oi.subtotal:.2f}",
                     font=FS, bg=BG, fg=TEXT).pack(side="right")

        tk.Frame(f, bg=BORDER, height=1).pack(fill="x", pady=8)

        for label, val, color in [
            ("Subtotal",  f"${sub:.2f}",   TEXT),
            ("Discount",  f"-${disc:.2f}", SUCCESS if disc > 0 else MUTED),
            ("TOTAL",     f"${grand:.2f}", ACCENT),
        ]:
            r = tk.Frame(f, bg=BG); r.pack(fill="x", pady=1)
            tk.Label(r, text=label,
                     font=("Helvetica",10,"bold" if label=="TOTAL" else "normal"),
                     bg=BG, fg=MUTED if label!="TOTAL" else color).pack(side="left")
            tk.Label(r, text=val,
                     font=("Georgia",14 if label=="TOTAL" else 10,"bold"),
                     bg=BG, fg=color).pack(side="right")

        tk.Frame(f, bg=BORDER, height=1).pack(fill="x", pady=8)
        tk.Label(f, text=pay_line, font=FM, bg=BG, fg=MUTED, wraplength=340).pack()
        tk.Label(f, text="\nThank you for dining with us! 🍽",
                 font=("Georgia",11,"italic"), bg=BG, fg=MUTED).pack(pady=8)

        def _done():
            self.order.clear()
            self.app._refresh_cart()
            rec.destroy()
            self.destroy()

        sbtn(f, "  ✓  Done — New Order", _done, color=SUCCESS, fg=BG).pack(fill="x", pady=(8,0))


if __name__ == "__main__":
    app = RestaurantApp()
    app.mainloop()