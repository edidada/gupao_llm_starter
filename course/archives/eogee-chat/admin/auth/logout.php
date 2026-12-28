<?php
session_start();

// 检查是否已登录
if (isset($_SESSION['user'])) {
    // 销毁会话
    session_unset();
    session_destroy();
    
    // 重定向到主页或其他页面
    header("Location: /admin/auth/login.php");
    exit();
} else {
    // 如果未登录，直接重定向到主页或其他页面
    header("Location: /admin/auth/login.php");
    exit();
}
?>
