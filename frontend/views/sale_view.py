import customtkinter as ctk
from tkinter import messagebox
from typing import Optional, Dict, List
from frontend.services.sale_service import SaleService
from frontend.services.customer_service import CustomerService
from frontend.services.product_service import ProductService
from frontend.config import COLORS

class SaleView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self.cart_items: List[Dict] = []
        self.selected_customer: Optional[Dict] = None
        self.selected_product: Optional[Dict] = None

        # Columna Izquierda: Generar Venta
        self.checkout_frame = ctk.CTkFrame(self, corner_radius=10)
        self.checkout_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        ctk.CTkLabel(
            self.checkout_frame,
            text="Nueva Venta",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(padx=20, pady=(20, 12))

        # --- Requerimiento A: Búsqueda de Cliente por Email ---
        cust_search_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        cust_search_frame.pack(padx=20, pady=(4, 2), fill="x")

        self.txt_customer_email = ctk.CTkEntry(
            cust_search_frame,
            placeholder_text="Email del cliente..."
        )
        self.txt_customer_email.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.txt_customer_email.bind("<Return>", lambda _event: self.search_customer())

        btn_search_cust = ctk.CTkButton(
            cust_search_frame,
            text="Buscar",
            width=75,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self.search_customer
        )
        btn_search_cust.pack(side="right")

        self.lbl_customer_status = ctk.CTkLabel(
            self.checkout_frame,
            text="Sin cliente seleccionado",
            text_color=COLORS["muted_text"],
            font=ctk.CTkFont(size=12),
            anchor="w"
        )
        self.lbl_customer_status.pack(padx=20, pady=(2, 10), fill="x")

        # --- Requerimiento B: Búsqueda Parcial de Producto ---
        prod_search_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        prod_search_frame.pack(padx=20, pady=(4, 2), fill="x")

        self.txt_product_query = ctk.CTkEntry(
            prod_search_frame,
            placeholder_text="Buscar producto (ej: mesa)..."
        )
        self.txt_product_query.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.txt_product_query.bind("<Return>", lambda _event: self.search_product())

        btn_search_prod = ctk.CTkButton(
            prod_search_frame,
            text="Buscar",
            width=75,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self.search_product
        )
        btn_search_prod.pack(side="right")

        # Contenedor dinámico para resultados múltiples de productos
        self.product_results_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        self.product_results_frame.pack(padx=20, pady=(2, 2), fill="x")

        self.lbl_product_status = ctk.CTkLabel(
            self.checkout_frame,
            text="Sin producto seleccionado",
            text_color=COLORS["muted_text"],
            font=ctk.CTkFont(size=12),
            anchor="w"
        )
        self.lbl_product_status.pack(padx=20, pady=(2, 8), fill="x")

        # Cantidad y Carrito
        self.txt_qty = ctk.CTkEntry(self.checkout_frame, placeholder_text="Cantidad")
        self.txt_qty.pack(padx=20, pady=6, fill="x")
        self.txt_qty.bind("<Return>", lambda _event: self.add_to_cart())

        btn_add = ctk.CTkButton(
            self.checkout_frame,
            text="Agregar al Carrito",
            command=self.add_to_cart,
            fg_color=COLORS["info"],
            hover_color=COLORS["info_hover"]
        )
        btn_add.pack(padx=20, pady=6, fill="x")

        self.cart_box = ctk.CTkTextbox(self.checkout_frame, height=110)
        self.cart_box.pack(padx=20, pady=6, fill="x")

        self.lbl_total = ctk.CTkLabel(
            self.checkout_frame,
            text="Total: $0.00",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.lbl_total.pack(padx=20, pady=6)

        btn_process = ctk.CTkButton(
            self.checkout_frame,
            text="Confirmar Venta",
            command=self.process_sale,
            fg_color=COLORS["success"],
            hover_color=COLORS["success_hover"]
        )
        btn_process.pack(padx=20, pady=(4, 15), fill="x")

        # Columna Derecha: Historial y Detalles
        self.history_frame = ctk.CTkFrame(self, corner_radius=10)
        self.history_frame.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        ctk.CTkLabel(
            self.history_frame,
            text="Registro de Ventas",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", padx=15, pady=15)

        self.scroll = ctk.CTkScrollableFrame(self.history_frame)
        self.scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.load_sales_history()

    def search_customer(self):
        email = self.txt_customer_email.get().strip()
        if not email:
            self.selected_customer = None
            self.lbl_customer_status.configure(
                text="Ingresá un email para buscar.",
                text_color=COLORS["status_err"]
            )
            return

        customer, err = CustomerService.search_by_email(email)
        if err or not customer:
            self.selected_customer = None
            self.lbl_customer_status.configure(
                text=f"✗ {err or 'Cliente no encontrado'}",
                text_color=COLORS["status_err"]
            )
            return

        self.selected_customer = customer
        phone_info = f" ({customer['phone']})" if customer.get("phone") else ""
        self.lbl_customer_status.configure(
            text=f"✓ Cliente: #{customer['id']} {customer['name']}{phone_info}",
            text_color=COLORS["status_ok"]
        )

    def _clear_product_results(self):
        for widget in self.product_results_frame.winfo_children():
            widget.destroy()

    def _select_product(self, product: Dict):
        self.selected_product = product
        self._clear_product_results()
        self.lbl_product_status.configure(
            text=f"✓ Seleccionado: #{product['id']} {product['name']} | ${product['price']:.2f} (Stock: {product['stock']})",
            text_color=COLORS["status_ok"]
        )

    def search_product(self):
        query = self.txt_product_query.get().strip()
        self._clear_product_results()

        if not query:
            self.selected_product = None
            self.lbl_product_status.configure(
                text="Ingresá un nombre de producto para buscar.",
                text_color=COLORS["status_err"]
            )
            return

        products, err = ProductService.search_by_name(query)
        if err:
            self.selected_product = None
            self.lbl_product_status.configure(
                text=f"✗ {err}",
                text_color=COLORS["status_err"]
            )
            return

        if not products:
            self.selected_product = None
            self.lbl_product_status.configure(
                text="✗ No se encontraron productos con ese criterio.",
                text_color=COLORS["status_err"]
            )
            return

        if len(products) == 1:
            self._select_product(products[0])
            return

        # Más de 1 coincidencia: mostrar opciones para elegir
        self.selected_product = None
        self.lbl_product_status.configure(
            text=f"Se encontraron {len(products)} productos. Elegí uno:",
            text_color=COLORS["muted_text"]
        )

        for prod in products:
            btn_opt = ctk.CTkButton(
                self.product_results_frame,
                text=f"#{prod['id']} {prod['name']} (${prod['price']:.2f}) [Stock: {prod['stock']}]",
                fg_color=COLORS["bg_card"],
                hover_color=COLORS["primary_hover"],
                anchor="w",
                height=28,
                command=lambda p=prod: self._select_product(p)
            )
            btn_opt.pack(fill="x", pady=2)

    def add_to_cart(self):
        if not self.selected_product:
            messagebox.showwarning("Atención", "Primero buscá y seleccioná un producto")
            return

        qty_str = self.txt_qty.get().strip()
        if not qty_str.isdigit():
            messagebox.showwarning("Atención", "Ingresá una cantidad numérica válida")
            return

        qty = int(qty_str)
        if qty <= 0:
            messagebox.showwarning("Atención", "La cantidad debe ser mayor a cero")
            return

        already_in_cart = sum(
            item["quantity"] for item in self.cart_items
            if item["product_id"] == self.selected_product["id"]
        )
        if qty + already_in_cart > self.selected_product["stock"]:
            messagebox.showwarning(
                "Stock insuficiente",
                f"Stock disponible: {self.selected_product['stock']} (ya tenés {already_in_cart} en el carrito)."
            )
            return

        subtotal = self.selected_product["price"] * qty
        self.cart_items.append({
            "product_id": self.selected_product["id"],
            "name": self.selected_product["name"],
            "quantity": qty,
            "price": self.selected_product["price"],
            "subtotal": subtotal
        })

        self.update_cart_display()
        self.txt_qty.delete(0, "end")

    def update_cart_display(self):
        self.cart_box.delete("1.0", "end")
        total = 0.0
        for item in self.cart_items:
            self.cart_box.insert("end", f"{item['name']} x{item['quantity']} = ${item['subtotal']:.2f}\n")
            total += item["subtotal"]
        self.lbl_total.configure(text=f"Total: ${total:.2f}")

    def process_sale(self):
        if not self.selected_customer or not self.cart_items:
            messagebox.showwarning("Atención", "Debe fijar un cliente y tener productos en el carrito")
            return

        customer_id = self.selected_customer["id"]
        items_payload = [{"product_id": i["product_id"], "quantity": i["quantity"]} for i in self.cart_items]

        ok, err = SaleService.create_sale(customer_id, items_payload)
        if not ok:
            messagebox.showerror("Error", err)
            return

        messagebox.showinfo("Éxito", "Venta procesada con éxito")
        self.cart_items.clear()
        self.update_cart_display()
        self.selected_product = None
        self._clear_product_results()
        self.lbl_product_status.configure(text="Sin producto seleccionado", text_color=COLORS["muted_text"])
        self.load_sales_history()

    def load_sales_history(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        sales, _ = SaleService.get_all()
        if not sales:
            return

        for s in sales:
            card = ctk.CTkFrame(self.scroll, corner_radius=8, fg_color=COLORS["bg_card"])
            card.pack(fill="x", padx=5, pady=5)

            ctk.CTkLabel(
                card,
                text=f"Venta #{s['id']} | Cliente: {s['customer_name']} | Fecha: {s['date']} | Total: ${s['total']:.2f}",
                font=ctk.CTkFont(size=13, weight="bold")
            ).pack(anchor="w", padx=10, pady=(8, 4))

            details_text = " | ".join([
                f"{item['product_name']} (x{item['quantity']} a ${item['unit_price']:.2f})"
                for item in s["items"]
            ])
            ctk.CTkLabel(
                card,
                text=f"Detalle: {details_text}",
                text_color=COLORS["muted_text"],
                font=ctk.CTkFont(size=12)
            ).pack(anchor="w", padx=10, pady=(0, 8))

    def refresh(self):
        """Actualiza el historial de ventas al enfocar la vista."""
        self.load_sales_history()
