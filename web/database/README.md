# Database Setup (Supabase PostgreSQL)

1. Mở **Supabase Dashboard** -> **SQL Editor**.
2. Chạy toàn bộ nội dung file `schema.sql` để tạo 6 bảng và các index.
3. Chạy toàn bộ nội dung file `policies.sql` để bật RLS chỉ đọc (`SELECT`).
4. Dùng `SUPABASE_URL` và `SUPABASE_SERVICE_ROLE_KEY` trong `.env` để chạy script nạp dữ liệu từ `data/clustering/` và `data/experiments/m3/` ở bước tiếp theo.
