select p.purchase_id, p.reader_id, p.book_id, b.author_id, p.quantity, p.created_at,
       b.price as unit_price, (p.quantity * b.price)::numeric(14,2) as total_amount
from {{ ref('stg_purchases') }} p
join {{ ref('dim_readers') }} r on r.reader_id = p.reader_id
join {{ ref('dim_books') }} b on b.book_id = p.book_id
join {{ ref('dim_authors') }} a on a.author_id = b.author_id
