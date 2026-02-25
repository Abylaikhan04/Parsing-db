SELECT
  rr.id,
  rr.reason,
  rr.comment,
  rr.status,
  rr.admin_comment,
  rr.created_at,
  rr.reviewed_at,
  r.name AS restaurant_name,
  u.name AS user_name
FROM restaurant_reports rr
JOIN restaurants r ON r.id = rr.restaurant_id
LEFT JOIN users u ON u.id = rr.user_id
ORDER BY rr.created_at DESC
