package auth;

import java.io.IOException;
import java.net.InetSocketAddress;

import com.mysql.cj.jdbc.MysqlDataSource;
import com.sun.net.httpserver.HttpServer;

public final class AuthServer {
    public static void main(String[] args) throws IOException {
        MysqlDataSource dataSource = new MysqlDataSource();
        dataSource.setURL(requiredEnv("AUTH_DB_URL"));
        dataSource.setUser(requiredEnv("AUTH_DB_USER"));
        dataSource.setPassword(requiredEnv("AUTH_DB_PASSWORD"));

        AuthService service = new AuthService(dataSource);
        AuthHandler handler = new AuthHandler(service);

        HttpServer server = HttpServer.create(
                new InetSocketAddress("127.0.0.1", 8081), 0
        );
        server.createContext("/auth/", handler);
        server.start();

        System.out.println("Auth service listening on http://127.0.0.1:8081");
    }

    private static String requiredEnv(String name) {
        String value = System.getenv(name);
        if (value == null) {
            throw new IllegalStateException("Missing environment variable " + name);
        }
        return value;
    }
}