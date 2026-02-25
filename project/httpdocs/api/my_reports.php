$user = getUserFromBearer($pdo);
if (!$user) {
  http_response_code(401);
  exit;
}

$stmt = $pdo->prepare("
  SELECT
    rr.reason,
    rr.status,
    rr.created_at,
    rr.admin_comment,
    r.name AS restaurant_name
  FROM restaurant_reports rr
  JOIN restaurants r ON r.id = rr.restaurant_id
  WHERE rr.user_id = ?
  ORDER BY rr.created_at DESC
");
$stmt->execute([$user['id']]);

echo json_encode(['reports' => $stmt->fetchAll()]);
