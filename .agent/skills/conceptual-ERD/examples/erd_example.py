#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Example usage of ErdDiagram to generate a standard E-commerce / Bookstore Conceptual ERD.
"""

import sys
import os

# Add scripts to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts")))
from erd_generator import ErdDiagram

def main():
    erd = ErdDiagram(name="Bookstore_Conceptual_ERD", width=1350, height=600)

    # Entities
    # Row 1
    e_msg = erd.add_entity("Mesage", 50, 150, 80, 38)
    e_chat = erd.add_entity("Chat", 190, 150, 80, 38)
    e_cust = erd.add_entity("Customer", 380, 150, 90, 38)
    e_cart = erd.add_entity("Cart", 570, 150, 80, 38)
    e_book = erd.add_entity("Book", 780, 150, 80, 38)
    e_shop = erd.add_entity("Shop", 1020, 150, 90, 38)

    # Above Row 1
    e_cat = erd.add_entity("Category", 910, 80, 85, 38)

    # Row 2
    e_pay = erd.add_entity("Payment", 190, 300, 85, 38)
    e_order = erd.add_entity("Order", 380, 300, 90, 38)
    e_detail = erd.add_entity("OrderDetails", 770, 300, 100, 38)
    e_fb = erd.add_entity("Feedback", 940, 300, 90, 38)
    e_resp = erd.add_entity("Response", 1140, 300, 90, 38)

    # Row 3
    e_ret = erd.add_entity("ReturnRequest", 560, 380, 110, 38)

    # Row 4
    e_deliv = erd.add_entity("Delivery", 380, 490, 90, 38)
    e_refund = erd.add_entity("Refund", 570, 490, 90, 38)

    # Pure Crow's foot edges (No diamonds)
    # Chat - Shop (top)
    erd.add_relationship(e_chat, e_shop, "ERmandOne", "ERmandOne", "exitX=0.5;exitY=0;", "entryX=0.5;entryY=0;")
    
    # Mesage - Chat
    erd.add_relationship(e_msg, e_chat, "ERzeroToMany", "ERmandOne", "right", "left")

    # Chat - Customer
    erd.add_relationship(e_chat, e_cust, "ERzeroToMany", "ERmandOne", "right", "left")

    # Customer - Cart
    erd.add_relationship(e_cust, e_cart, "ERmandOne", "ERmandOne", "right", "left")

    # Cart - Book
    erd.add_relationship(e_cart, e_book, "ERzeroToMany", "ERzeroToMany", "right", "left")

    # Book - Category
    erd.add_relationship(e_book, e_cat, "ERzeroToMany", "ERzeroToMany", "top", "left")

    # Book - Shop
    erd.add_relationship(e_book, e_shop, "ERzeroToMany", "ERzeroToMany", "right", "left")

    # Customer - Order
    erd.add_relationship(e_cust, e_order, "ERmandOne", "ERzeroToMany", "bottom", "top")

    # Payment - Order
    erd.add_relationship(e_pay, e_order, "ERmandOne", "ERmandOne", "right", "left")

    # Order - OrderDetails
    erd.add_relationship(e_order, e_detail, "ERmandOne", "ERoneToMany", "right", "left")

    # Book - OrderDetails
    erd.add_relationship(e_book, e_detail, "ERmandOne", "ERzeroToMany", "bottom", "top")

    # OrderDetails - Feedback
    erd.add_relationship(e_detail, e_fb, "ERmandOne", "ERzeroToOne", "right", "left")

    # Feedback - Response
    erd.add_relationship(e_fb, e_resp, "ERmandOne", "ERzeroToOne", "right_bottom", "right_bottom")

    # Shop - Feedback
    erd.add_relationship(e_shop, e_fb, "ERmandOne", "ERzeroToMany", "bottom_left", "right_top")

    # Shop - Response
    erd.add_relationship(e_shop, e_resp, "ERmandOne", "ERzeroToMany", "bottom_right", "top")

    # Order - Delivery
    erd.add_relationship(e_order, e_deliv, "ERzeroToMany", "ERmandOne", "bottom_left", "bottom_left")

    # Order - ReturnRequest
    erd.add_relationship(e_order, e_ret, "ERmandOne", "ERmandOne", "bottom_right", "left")

    # ReturnRequest - Refund
    erd.add_relationship(e_ret, e_refund, "ERmandOne", "ERmandOne", "bottom", "top")

    # Shop - ReturnRequest
    erd.add_relationship(e_shop, e_ret, "ERmandOne", "ERzeroToMany", "bottom", "right_bottom")

    out_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "output"))
    drawio_path, svg_path = erd.save(out_dir, "Sample_Conceptual_ERD")
    print(f"Generated example files:\n  {drawio_path}\n  {svg_path}")

if __name__ == "__main__":
    main()
