select purchase_id, reader_id, book_id, quantity, purchased_at::timestamp as created_at
from {{ source('raw_bookstore', 'purchases') }}
