select reader_id, full_name, email, registered_on from {{ ref('stg_readers') }}
