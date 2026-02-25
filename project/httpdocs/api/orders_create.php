// проверить, есть ли реферал
$stmt = $pdo->prepare("
    SELECT * FROM referrals
    WHERE invited_id = ? AND is_rewarded = 0
");
$stmt->execute([$userId]);
$ref = $stmt->fetch();

if ($ref) {
    // начисляем бонус пригласившему
    $pdo->prepare("UPDATE users SET bonus = bonus + 500 WHERE id = ?")
        ->execute([$ref['inviter_id']]);

    $pdo->prepare("UPDATE referrals SET is_rewarded = 1 WHERE id = ?")
        ->execute([$ref['id']]);
}
