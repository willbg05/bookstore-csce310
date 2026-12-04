package auth;

import java.io.IOException;
import java.sql.SQLException;
import java.util.Map;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpHandler;

public final class AuthHandler implements HttpHandler {
    private static final int MAX_LOGIN_BYTES = 4096;

    private final AuthService service;
    private final ObjectMapper json = new ObjectMapper();

    public AuthHandler(AuthService service) {
        this.service = service;
    }

    @Override
    public void handle(HttpExchange exchange) throws IOException {
        try (exchange) {
            exchange.getResponseHeaders().set("Cache-Control", "no-store");

            String path = exchange.getRequestURI().getPath();
            String expectedMethod = switch (path) {
                case "/auth/login", "/auth/logout", "/auth/register" -> "POST";
                case "/auth/session" -> "GET";
                default -> null;
            };

            if (expectedMethod == null) {
                sendJson(exchange, 404, Map.of("error", "Route not found"));
                return;
            }

            if (!expectedMethod.equals(exchange.getRequestMethod())) {
                exchange.getResponseHeaders().set("Allow", expectedMethod);
                sendJson(exchange, 405, Map.of("error", "Method not allowed"));
                return;
            }

            try {
                switch (path) {
                    case "/auth/login" -> login(exchange);
                    case "/auth/session" -> session(exchange);
                    case "/auth/logout" -> logout(exchange);
                    case "/auth/register" -> register(exchange);
                }
            } catch (SQLException e) {
                System.err.println("Auth database error. SQL state: " + e.getSQLState());
                sendJson(exchange, 500, Map.of("error", "Authentication service error"));
            }
        }
    }

    private void login(HttpExchange exchange) throws IOException, SQLException {
        byte[] body = exchange.getRequestBody().readNBytes(MAX_LOGIN_BYTES + 1);
        if (body.length > MAX_LOGIN_BYTES) {
            sendJson(exchange, 413, Map.of("error", "Request body too large"));
            return;
        }

        JsonNode credentials;
        try {
            credentials = json.readTree(body);
        } catch (JsonProcessingException e) {
            sendJson(exchange, 400, Map.of("error", "Invalid JSON"));
            return;
        }

        if (credentials == null
                || !credentials.path("username").isTextual()
                || !credentials.path("password").isTextual()
                || credentials.path("username").asText().isBlank()
                || credentials.path("password").asText().isEmpty()) {
            sendJson(exchange, 400, Map.of("error", "Username and password are required"));
            return;
        }

        var result = service.login(
                credentials.path("username").asText(),
                credentials.path("password").asText()
        );

        if (result.isEmpty()) {
            sendJson(exchange, 401, Map.of("error", "Invalid username or password"));
            return;
        }

        var login = result.get();
        sendJson(exchange, 200, Map.of("user_id", login.userId(), "token", login.token(), "role", login.role()));
    }

    private void register(HttpExchange exchange) throws IOException, SQLException {
        byte[] body = exchange.getRequestBody()
                .readNBytes(MAX_LOGIN_BYTES + 1);

        if (body.length > MAX_LOGIN_BYTES) {
            sendJson(exchange, 413, Map.of(
                "error", "Request body too large"
            ));
            return;
        }

        JsonNode data;

        try {
            data = json.readTree(body);
        } catch (JsonProcessingException e) {
            sendJson(exchange, 400, Map.of(
                "error", "Invalid JSON"
            ));
            return;
        }

        if (data == null
                || !data.path("username").isTextual()
                || !data.path("password").isTextual()
                || !data.path("email").isTextual()) {

            sendJson(exchange, 400, Map.of(
                "error", "Username, password, and email are required"
            ));
            return;
        }

        String username = data.path("username").asText().strip();
        String password = data.path("password").asText();
        String email = data.path("email").asText().strip();

        if (username.isBlank()
                || username.length() > 100
                || email.length() > 254
                || !email.matches("^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$")) {

            sendJson(exchange, 400, Map.of(
                "error", "Invalid registration information"
            ));
            return;
        }

        try {
            service.register(username, password, email);

        } catch (SQLException e) {
            if (e.getErrorCode() == 1062) {
                sendJson(exchange, 409, Map.of(
                    "error", "Username already exists"
                ));
                return;
            }

            throw e;
        }

        sendJson(exchange, 201, Map.of(
            "message", "Account created"
        ));
    }

    private void session(HttpExchange exchange) throws IOException, SQLException {
        var user = service.getSessionUser(bearerToken(exchange));

        if (user.isEmpty()) {
            sendUnauthorized(exchange);
            return;
        }

        var session = user.get();

        sendJson(exchange, 200, Map.of(
            "user_id", session.userId(),
            "role", session.role()
        ));
    }

    private void logout(HttpExchange exchange) throws IOException, SQLException {
        String token = bearerToken(exchange);
        if (token == null) {
            sendUnauthorized(exchange);
            return;
        }

        service.logout(token);
        exchange.sendResponseHeaders(204, -1);
    }

    private static String bearerToken(HttpExchange exchange) {
        String header = exchange.getRequestHeaders().getFirst("Authorization");
        if (header == null || !header.regionMatches(true, 0, "Bearer ", 0, 7)) {
            return null;
        }

        String token = header.substring(7).trim();
        return token.isEmpty() ? null : token;
    }

    private void sendUnauthorized(HttpExchange exchange) throws IOException {
        exchange.getResponseHeaders().set("WWW-Authenticate", "Bearer");
        sendJson(exchange, 401, Map.of("error", "Valid session required"));
    }

    private void sendJson(HttpExchange exchange, int status, Map<String, ?> body)
            throws IOException {
        byte[] bytes = json.writeValueAsBytes(body);
        exchange.getResponseHeaders().set("Content-Type", "application/json");
        exchange.sendResponseHeaders(status, bytes.length);
        exchange.getResponseBody().write(bytes);
    }
}