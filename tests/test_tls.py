"""The client checks the server certificate before it sends the login."""
import socket
import ssl
import subprocess
import threading

import pytest

from mail_monitor import EmailClient, EmailMonitor

PASSWORD = "stub-password"

OPENSSL_CONFIG = """
[req]
distinguished_name = name
x509_extensions = extensions
prompt = no
[name]
CN = localhost
[extensions]
subjectAltName = DNS:localhost
basicConstraints = critical,CA:TRUE
keyUsage = critical,digitalSignature,keyCertSign
subjectKeyIdentifier = hash
"""


@pytest.fixture(scope="module")
def cert(tmp_path_factory):
    """Path of a file with a new key and its self-signed certificate for localhost."""
    folder = tmp_path_factory.mktemp("tls")
    (folder / "openssl.cnf").write_text(OPENSSL_CONFIG)
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                    "-days", "2", "-config", "openssl.cnf",
                    "-keyout", "key.pem", "-out", "cert.pem"],
                   cwd=folder, check=True, capture_output=True)
    both = folder / "both.pem"
    both.write_text((folder / "key.pem").read_text() + (folder / "cert.pem").read_text())
    return str(both)


class ImapStub:
    """TLS server on a free loopback port. ``received`` holds each line it reads."""

    def __init__(self, cert):
        self.received = []
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.context.load_cert_chain(cert)
        self.listener = socket.create_server(("127.0.0.1", 0))
        self.listener.settimeout(5)
        self.port = self.listener.getsockname()[1]
        self.thread = threading.Thread(target=self.serve, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.thread.join(timeout=10)
        self.listener.close()
        assert not self.thread.is_alive()

    def serve(self):
        connection, _ = self.listener.accept()
        with connection:
            connection.settimeout(10)
            try:
                tls = self.context.wrap_socket(connection, server_side=True)
            except OSError:  # the client refused the certificate
                return
            with tls, tls.makefile("rb") as lines:
                tls.sendall(b"* OK ready\r\n")
                try:
                    for line in lines:
                        self.received.append(line)
                        tls.sendall(self.answer(line))
                except OSError:  # the client closed the connection
                    pass

    @staticmethod
    def answer(line):
        tag, command = line.split()[:2]
        data = {b"CAPABILITY": b"* CAPABILITY IMAP4rev1\r\n",
                b"SEARCH": b"* SEARCH\r\n",
                b"LOGOUT": b"* BYE\r\n"}.get(command, b"")
        return data + tag + b" OK done\r\n"


def client(port, address="localhost", **kwargs):
    return EmailClient("user", PASSWORD, address, port, **kwargs)


def test_untrusted_certificate_is_refused_before_login(cert):
    with ImapStub(cert) as server:
        with pytest.raises(ssl.SSLCertVerificationError):
            client(server.port).list_emails()
    assert server.received == []


def test_certificate_for_another_name_is_refused_before_login(cert):
    trusting = ssl.create_default_context(cafile=cert)
    with ImapStub(cert) as server:
        with pytest.raises(ssl.SSLCertVerificationError, match="127.0.0.1"):
            client(server.port, "127.0.0.1", ssl_context=trusting).list_emails()
    assert server.received == []


def test_certificate_that_the_system_trusts_is_accepted(cert, monkeypatch):
    monkeypatch.setenv("SSL_CERT_FILE", cert)
    with ImapStub(cert) as server:
        assert client(server.port).list_emails() == []
    assert any(PASSWORD.encode() in line for line in server.received)


def test_monitor_uses_the_given_context(cert):
    trusting = ssl.create_default_context(cafile=cert)
    with ImapStub(cert) as server:
        monitor = EmailMonitor("user", PASSWORD, "localhost", server.port,
                               ssl_context=trusting)
        assert monitor.email.list_emails() == []
    assert any(PASSWORD.encode() in line for line in server.received)
