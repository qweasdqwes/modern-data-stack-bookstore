select book_id, title, author_id, price, price_corrected from {{ ref('stg_books') }}
