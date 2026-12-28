<?php
header("Content-Type: text/plain; charset=utf-8");

// 基础验证
if (empty($_POST['round']) || empty($_POST['content'])) {
    die("错误：缺少必要参数");
}

// 变量赋值
$content = $_POST["content"];
$round = $_POST["round"];

// 使用正则表达式匹配“# ”之间的内容
preg_match_all('/# (.*?)(?=# |$)/s', $content, $matches);

// 根据轮次输出对应的内容
if (isset($matches[1][$round - 1])) {
    echo $matches[1][$round - 1];
} else {
    echo "错误：轮次不存在";
}