<?php
header("Content-Type: text/plain; charset=utf-8");

// 基础验证
if (empty($_POST['db_name']) || empty($_POST['sql_query'])) {
    die("错误：缺少必要参数");
}

// 获取参数
$db_name = $_POST['db_name'];
$sql_query = $_POST['sql_query'];


// 获取最后一个换行后的内容（兼容不同换行数量）
$lines = explode("\n\n", $sql_query);
$sql_query = trim(end(array_filter($lines, function($line) {
    return trim($line) !== '';
})));

// 新增代码：去除可能的代码块标记
$sql_query = str_replace(['```sql', '```'], '', $sql_query);
$sql_query = trim($sql_query);

// 连接数据库
$conn = mysqli_connect("127.0.0.1", "root", "root", $db_name);

// 检测连接
if (!$conn) {
    die("连接失败: ". mysqli_connect_error());
}

$conn->set_charset('utf8');

// 执行SQL查询
$result = mysqli_query($conn, $sql_query);

// 输出结果
if ($result) {
    if (mysqli_num_rows($result) > 0) {
        // 动态显示所有字段
        $first_row = true;
        while($row = mysqli_fetch_assoc($result)) {
            // 输出表头（仅第一次循环）
            if ($first_row) {
                echo implode(" | ", array_keys($row)) . "\n";
                $first_row = false;
            }
            // 输出数据行
            echo implode(" | ", array_map(function($v) {
                return is_null($v) ? 'NULL' : $v;
            }, $row)) . "\n";
        }
    } else {
        echo "0 results\n";
    }
} else {
    echo "查询错误: ". mysqli_error($conn) . "\n";
}

// 关闭数据库连接
mysqli_close($conn);
?>
