select book_id, author_id, title, greatest(price, 0)::numeric(10,2) as price,
       (price < 0) as price_corrected
from {{ source('raw_bookstore', 'books') }}
