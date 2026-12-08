select review_id, user_id as reader_id, product_id as book_id, rating, comment from {{ source('raw_bookstore', 'reviews') }}
