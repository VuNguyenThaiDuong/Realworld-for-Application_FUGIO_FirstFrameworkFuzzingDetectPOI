<?php
// Vulnerable app with POP chain for FUGIO testing

// POP Chain: __destruct() → User::cleanup() → FileHandler::read() → file_get_contents()
class User {
    public $handler;
    
    public function __destruct() {
        // Gadget 1: Call cleanup method
        if ($this->handler) {
            $this->cleanup();
        }
    }
    
    public function cleanup() {
        // Gadget 2: Call read method on handler
        if (method_exists($this->handler, 'read')) {
            $this->handler->read();
        }
    }
}

class FileHandler {
    public $file;
    
    public function read() {
        // Sink: file_get_contents
        if ($this->file) {
            return file_get_contents($this->file);
        }
        return null;
    }
}

// POP Chain: __wakeup() → Config::init() → Logger::write() → file_put_contents()
class Config {
    public $logger;
    
    public function __wakeup() {
        // Gadget 1: Call init method
        $this->init();
    }
    
    public function init() {
        // Gadget 2: Call write method on logger
        if ($this->logger && method_exists($this->logger, 'write')) {
            $this->logger->write();
        }
    }
}

class Logger {
    public $path;
    public $data;
    
    public function write() {
        // Sink: file_put_contents
        if ($this->path && $this->data) {
            return file_put_contents($this->path, $this->data);
        }
        return false;
    }
}

// POP Chain: __toString() → Cache::get() → Database::query() → file_get_contents()
class Cache {
    public $db;
    
    public function __toString() {
        // Gadget 1: Call get method
        return $this->get();
    }
    
    public function get() {
        // Gadget 2: Call query method on db
        if ($this->db && method_exists($this->db, 'query')) {
            return $this->db->query();
        }
        return '';
    }
}

class Database {
    public $file;
    
    public function query() {
        // Sink: file_get_contents
        if ($this->file) {
            return file_get_contents($this->file);
        }
        return '';
    }
}

// Main code
error_reporting(E_ALL);
ini_set('display_errors', 0); // Don't show errors in production, but log them

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['data'])) {
    $input = $_POST['data'];
    
    // Try base64 decode
    $decoded = base64_decode($input, true);
    if ($decoded !== false && $decoded !== $input) {
        $input = $decoded;
    }
    
    // VULNERABLE: Direct unserialize
    try {
        $obj = unserialize($input);
        
        if (is_object($obj)) {
            // Trigger magic methods
            if (method_exists($obj, '__toString')) {
                $str = (string)$obj;
            }
            unset($obj);
        }
        
        echo "Unserialize successful\n";
    } catch (Exception $e) {
        echo "Error: " . $e->getMessage() . "\n";
    } catch (Error $e) {
        echo "Error: " . $e->getMessage() . "\n";
    }
} else {
    // Simple form
    echo '<form method="POST">';
    echo '<textarea name="data" rows="5" cols="50"></textarea><br>';
    echo '<button type="submit">Submit</button>';
    echo '</form>';
}
?>
