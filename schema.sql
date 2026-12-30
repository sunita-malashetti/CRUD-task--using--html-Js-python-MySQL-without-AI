CREATE DATABASE IF NOT EXISTS `crud-task-python`;
USE `crud-task-python`;

CREATE TABLE IF NOT EXISTS users (
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    emailid VARCHAR(254) NOT NULL PRIMARY KEY,
    password VARCHAR(255) NOT NULL
);
