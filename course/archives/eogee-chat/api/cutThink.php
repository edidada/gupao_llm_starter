<?php
header("Content-Type: text/plain; charset=utf-8");

// 基础验证
if (empty($_POST['content'])) {
    die("错误：缺少必要参数");
}

// 变量赋值并去除前后空白字符
$content = trim($_POST["content"]);

// 使用正则表达式移除<think>和</think>标签及其内容
$pattern = '/<think>.*?<\/think>/si';
$text_without_think = preg_replace($pattern, '', $content);

// 再次去除前后空白字符以确保输出没有换行符
$text_without_think = trim($text_without_think);

echo $text_without_think;
?>
