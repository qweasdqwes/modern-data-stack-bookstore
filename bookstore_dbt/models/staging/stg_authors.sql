select author_id, author_name from {{ source('raw_bookstore', 'authors') }}
