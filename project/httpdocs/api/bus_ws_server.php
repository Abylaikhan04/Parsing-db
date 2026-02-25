use Ratchet\MessageComponentInterface;
use Ratchet\ConnectionInterface;

class BusSocket implements MessageComponentInterface {
    protected $clients;

    public function __construct() {
        $this->clients = new SplObjectStorage;
    }

    public function onOpen(ConnectionInterface $conn) {
        $this->clients->attach($conn);
    }

    public function onClose(ConnectionInterface $conn) {
        $this->clients->detach($conn);
    }

    public function onMessage(ConnectionInterface $from, $msg) {}

    public function onError(ConnectionInterface $conn, \Exception $e) {
        $conn->close();
    }

    public function broadcast(array $data) {
        foreach ($this->clients as $client) {
            $client->send(json_encode($data));
        }
    }
}
