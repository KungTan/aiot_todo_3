<?php
// 1. 資料庫連線設定
$servername = "localhost";
$username = "test123"; // 你的 MySQL 帳號
$password = "test123"; // 你的 MySQL 密碼
$dbname = "aiotdb"; // 你剛才建立的資料庫名稱

// 建立連線
$conn = new mysqli($servername, $username, $password, $dbname);


// 檢查連線
if ($conn->connect_error) {
    die("連線失敗: " . $conn->connect_error);
}

// 2. 透過 HTTP GET 獲取參數
// 使用 isset 檢查參數是否存在，避免報錯
if (isset($_GET['temp']) && isset($_GET['humid'])) {

    $temp = $_GET['temp'];
    $humid = $_GET['humid'];

    // 3. 使用預擬陳述式準備 SQL
    $stmt = $conn->prepare("INSERT INTO sensors (temp, humid) VALUES (?, ?)");

    // "dd" 表示兩個參數都是雙精度浮點數 (double/float)
    $stmt->bind_param("dd", $temp, $humid);

    // 4. 執行並回傳結果
    if ($stmt->execute()) {
        echo "資料寫入成功！溫度: $temp, 濕度: $humid";
    }
    else {
        echo "錯誤: " . $stmt->error;
    }

    $stmt->close();
}
else {
    echo "請提供 temp 與 humid 參數。範例: addData.php?temp=25&humid=60";
}

$conn->close();
?>