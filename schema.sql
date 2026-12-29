CREATE DATABASE IF NOT EXISTS `crud python`;
USE `crud python`;

CREATE TABLE IF NOT EXISTS users (
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    emailid VARCHAR(254) NOT NULL PRIMARY KEY,
    password VARCHAR(255) NOT NULL
);
