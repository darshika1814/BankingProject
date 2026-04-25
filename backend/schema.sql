CREATE DATABASE IF NOT EXISTS banking_db;
USE banking_db;
 
-- ------------------------------------------------------------
--  Accounts Table
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS accounts (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    account_number   VARCHAR(12)  NOT NULL UNIQUE,          -- e.g. ACC000000001
    full_name        VARCHAR(100) NOT NULL,
    father_name      VARCHAR(100) NOT NULL,
    mother_name      VARCHAR(100) NOT NULL,
    dob              DATE         NOT NULL,
    gender           ENUM('Male','Female','Other') NOT NULL,
    address          TEXT         NOT NULL,
    aadhar_number    VARCHAR(12)  NOT NULL UNIQUE,           -- 12-digit Aadhaar
    mobile_number    VARCHAR(10)  NOT NULL UNIQUE,
    email            VARCHAR(150) NOT NULL UNIQUE,
    account_type     ENUM('Savings','Current') NOT NULL DEFAULT 'Savings',
    nomination_name  VARCHAR(100),                           -- optional nominee
    pin_hash         VARCHAR(255) NOT NULL,                  -- bcrypt-hashed PIN
    balance          DECIMAL(15,2) NOT NULL DEFAULT 0.00,
    is_active        BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                                           ON UPDATE CURRENT_TIMESTAMP
);
 
-- ------------------------------------------------------------
--  Transactions Table
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS transactions (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    transaction_id      VARCHAR(20)  NOT NULL UNIQUE,        -- e.g. TXN20240001
    account_number      VARCHAR(12)  NOT NULL,
    transaction_type    ENUM('DEPOSIT','WITHDRAWAL','TRANSFER_IN','TRANSFER_OUT') NOT NULL,
    amount              DECIMAL(15,2) NOT NULL,
    balance_after       DECIMAL(15,2) NOT NULL,
    related_account     VARCHAR(12)  DEFAULT NULL,           -- for transfers
    description         VARCHAR(255) DEFAULT NULL,
    created_at          TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
 
    CONSTRAINT fk_txn_account FOREIGN KEY (account_number)
        REFERENCES accounts(account_number)
        ON DELETE CASCADE
);
 
-- Index for fast transaction lookups
CREATE INDEX idx_txn_account   ON transactions(account_number);
CREATE INDEX idx_txn_created   ON transactions(created_at);
CREATE INDEX idx_acc_aadhar    ON accounts(aadhar_number);
CREATE INDEX idx_acc_mobile    ON accounts(mobile_number);