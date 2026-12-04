package auth;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Base64;
import java.util.Optional;

import javax.sql.DataSource;

import com.password4j.Argon2Function;
import com.password4j.Password;
import com.password4j.types.Argon2;


public class AuthService {

    private final DataSource dataSrc;

    public AuthService(DataSource dataSrc) {
        this.dataSrc = dataSrc;
    }

    public Optional<LoginResult> login(String username, String password) throws SQLException {
        Optional<User> found = findByUsername(username);

        if (found.isEmpty()) {
            return Optional.empty();
        }

        User user = found.get();
        if (!pwMatches(password, user.passwordHash())) {
            return Optional.empty();
        }

        String token = generateSessionToken();
        insertSession(token, user.id());
        return Optional.of(new LoginResult(user.id(), token, user.role()));
    }

    public void register(String username, String password, String email) throws SQLException {

        String passwordHash = hashPassword(password);

        String sql = """
            INSERT INTO users
                (username, password_hash, email, role)
            VALUES (?, ?, ?, 'customer')
            """;

        try (
            Connection connection = dataSrc.getConnection();
            PreparedStatement statement = connection.prepareStatement(sql)
        ) {
            statement.setString(1, username);
            statement.setString(2, passwordHash);
            statement.setString(3, email);

            statement.executeUpdate();
        }
    }

    public record LoginResult(long userId, String token, String role) {}

    private record User(long id, String passwordHash, String role) {}

    public record SessionUser(long userId, String role) {}

    private Optional<User> findByUsername(String username) throws SQLException {
        String sql = "SELECT id, password_hash, role FROM users WHERE username = ?";

        try (Connection connection = dataSrc.getConnection();
            PreparedStatement statement = connection.prepareStatement(sql)) {
                statement.setString(1, username);

                try (ResultSet rows = statement.executeQuery()) {
                    if (!rows.next()) {
                        return Optional.empty();
                    }

                    long id = rows.getLong("id");
                    String passwordHash = rows.getString("password_hash");
                    String role = rows.getString("role");

                    return Optional.of(new User(id, passwordHash, role));

                }
            }
    }

    private static final Argon2Function PASSWORD_HASHER =
        Argon2Function.getInstance(19 * 1024, 2, 1, 32, Argon2.ID);

    private static String hashPassword(String password) {
        return Password.hash(password)
                .addRandomSalt(16)
                .with(PASSWORD_HASHER)
                .getResult();
    }

    private boolean pwMatches(String password, String storedHash) {
        Argon2Function hasher = Argon2Function.getInstanceFromHash(storedHash);
        return Password.check(password, storedHash).with(hasher);
    }

    private static final SecureRandom SESSION_RANDOM = new SecureRandom();

    private static String generateSessionToken() {
        byte[] randomBytes = new byte[32];
        SESSION_RANDOM.nextBytes(randomBytes);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(randomBytes);
    }

    private static byte[] hashSessionToken(String token) {
        try {
            return MessageDigest.getInstance("SHA-256")
                    .digest(token.getBytes(StandardCharsets.UTF_8));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 is unavailable", e);
        }
    }

    private void insertSession(String token, long userId) throws SQLException {
        String sql = "INSERT INTO sessions (token_hash, user_id) VALUES (?, ?)";

        try (Connection connection = dataSrc.getConnection();
            PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setBytes(1, hashSessionToken(token));
            statement.setLong(2, userId);
            statement.executeUpdate();
        }
    }

    public Optional<SessionUser> getSessionUser(String token) throws SQLException {
        if (token == null || token.isBlank()) {
            return Optional.empty();
        }

        String sql = """
            SELECT sessions.user_id, users.role
            FROM sessions
            JOIN users ON sessions.user_id = users.id
            WHERE sessions.token_hash = ?
            """;

        try (
            Connection connection = dataSrc.getConnection();
            PreparedStatement statement = connection.prepareStatement(sql)
        ) {
            statement.setBytes(1, hashSessionToken(token));

            try (ResultSet rows = statement.executeQuery()) {
                if (!rows.next()) {
                    return Optional.empty();
                }

                return Optional.of(
                    new SessionUser(
                        rows.getLong("user_id"),
                        rows.getString("role")
                    )
                );
            }
        }
    }

    public void logout(String token) throws SQLException {
        if (token == null || token.isBlank()) {
            return;
        }

        String sql = "DELETE FROM sessions WHERE token_hash = ?";

        try (Connection connection = dataSrc.getConnection();
            PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setBytes(1, hashSessionToken(token));
            statement.executeUpdate();
        }
    }
}
