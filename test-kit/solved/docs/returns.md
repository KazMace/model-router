# Customer returns

`stockroom.returns.ReturnDesk` accepts returns against registered orders.
`stockroom.returns_rules` holds the rules and the refund arithmetic.

- An order is `{"id", "date", "lines": [{"no", "sku", "qty", "price"}]}`. A line is one row
  of the order; the same SKU can appear on several rows with different prices.
- A return lists `(line_no, qty)` items and one reason. It is accepted up to 30 days after the
  order date, inclusive.
- For each line the desk tracks how many units came back. No line may get back more than it
  bought, over any number of returns. `returnable(order_id)` reports `{line_no: units left}`.
- A return is all or nothing: if any item is refused, nothing is recorded.
- Refund per item is goods value (`price * qty`) less a restocking fee, rounded to cents
  with halves going up. Fees: defective 0%, wrong_item 0%, damaged 50%, changed_mind 15%.
- Money is Decimal throughout.
