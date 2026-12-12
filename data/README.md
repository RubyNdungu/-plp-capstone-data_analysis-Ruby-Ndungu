Phase 2 (Prepare — Data Documentation & Ethics/Privacy Statement)
Data Source, Licence, Date Accessed, Grain & Fields
Data Source: Synthetic retail sales dataset generated via the Section III Python script (np.random.default_rng(2026), n = 5000 rows, order_date starting 2026-01-01 plus 0 to 179 days).

Licence & Access Date: Internal synthetic project dataset created for analytics evaluation; accessed/generated December 2026 (or project date).

Table Grain: One row per order line/transaction (order_id from 1001 to 6000 in the base generator).

Fields Used:

order_id: Integer order identifier.

order_date: Order timestamp/date across a 180-day window starting 2026-01-01.

branch: Store/regional branch (Nairobi, Mombasa, Kisumu, Nakuru, Eldoret).

product: Item purchased (Phone at 15,000, Laptop at 65,000, Headphones at 2,500, Tablet at 28,000, Charger at 1,200).

quantity: Integer units ordered (1 to 5 in base generator).

channel: Sales channel (In-store, Online, Phone order).

unit_price: Unit price mapped from product.

Derived field in analysis: order_revenue (quantity * unit_price).

Ethics and Privacy Statement (Applying Section 3.23)
Personal or Sensitive Fields: The base synthetic schema contains transactional attributes (order_id, order_date, branch, product, quantity, channel, unit_price) and no direct personal identifiers (such as customer names, emails, phone numbers, national IDs, or street addresses). If real operational extracts include customer IDs, contact details, or exact delivery addresses, those fields are classified as personal/identifiable data.

What Was Removed or Pseudonymised: Direct identifiers are excluded prior to analysis; any customer-level keys in extended extracts would be dropped or hashed/pseudonymised with a salted key outside the public repository.

Why Published Outputs Cannot Identify Individuals: All published tables, charts, and summaries report aggregate metrics across orders, branches, products, channels, and time periods rather than individual customer profiles, preventing re-identification of any individual.
