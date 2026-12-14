package com.itcjj.campusmart.config;

import jakarta.annotation.PreDestroy;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.file.Files;
import java.nio.file.Path;

@Slf4j
@Component
@ConditionalOnProperty(name = "campusmart.dev-frontend.enabled", havingValue = "true")
public class LocalFrontendLauncher {
    @Value("${campusmart.dev-frontend.directory:web}")
    private String directory;

    @Value("${campusmart.dev-frontend.node:node}")
    private String node;

    private Process frontend;

    @EventListener(ApplicationReadyEvent.class)
    public void start() {
        if (frontend != null && frontend.isAlive()) {
            return;
        }
        try (Socket socket = new Socket()) {
            socket.connect(new InetSocketAddress("127.0.0.1", 5199), 500);
            log.info("5199 已有监听服务，跳过自动启动前端");
            return;
        } catch (IOException ignored) {
            // 没有正在监听的前端，交给 Vite 的 strictPort 最终检查端口。
        }

        try {
            Path web = Path.of(directory).toAbsolutePath().normalize();
            Path vite = web.resolve("node_modules/vite/bin/vite.js");
            if (!Files.isRegularFile(vite)) {
                log.warn("未找到 Vite，请先在 {} 安装前端依赖", web);
                return;
            }
            Path logs = Files.createDirectories(web.resolve("../target/startup").normalize());
            Path logfile = logs.resolve("idea-frontend.log");
            Process process = new ProcessBuilder(node, vite.toString(),
                    "--host", "127.0.0.1", "--port", "5199", "--strictPort")
                    .directory(web.toFile())
                    .redirectErrorStream(true)
                    .redirectOutput(logfile.toFile())
                    .start();
            frontend = process;
            log.info("已启动本地前端进程，Vite 就绪后访问 http://127.0.0.1:5199/login；日志 {}", logfile);
            process.onExit().thenAccept(exited -> {
                if (exited.exitValue() != 0) {
                    log.warn("本地前端进程退出（{}），请查看 {}", exited.exitValue(), logfile);
                }
            });
        } catch (IOException | RuntimeException e) {
            log.warn("本地前端自动启动失败，后端仍可使用：{}", e.getMessage());
        }
    }

    @PreDestroy
    public void stop() {
        Process process = frontend;
        if (process != null && process.isAlive()) {
            process.descendants().forEach(ProcessHandle::destroy);
            process.destroy();
        }
    }
}
