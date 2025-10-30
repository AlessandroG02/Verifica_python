-- MySQL dump 10.13  Distrib 8.0.40, for Win64 (x86_64)
--
-- Host: localhost    Database: eventi_db
-- ------------------------------------------------------
-- Server version	8.0.40

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `eventi`
--

DROP TABLE IF EXISTS `eventi`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `eventi` (
  `id` int NOT NULL AUTO_INCREMENT,
  `locale_id` int NOT NULL,
  `nome_evento` varchar(200) NOT NULL,
  `img` varchar(500) DEFAULT NULL,
  `descrizione` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_eventi_locale` (`locale_id`),
  CONSTRAINT `eventi_ibfk_1` FOREIGN KEY (`locale_id`) REFERENCES `locali` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `eventi`
--

LOCK TABLES `eventi` WRITE;
/*!40000 ALTER TABLE `eventi` DISABLE KEYS */;
INSERT INTO `eventi` VALUES (1,1,'Concerto di Chopin','\\static\\imgs\\eventi\\chopin composizione.png','Una serata dedicata al grande compositore polacco con le sue opere più celebri','2025-09-22 10:24:24'),(2,3,'Beethoven sul mare','\\static\\imgs\\eventi\\Beethoven.png',NULL,'2025-09-22 10:24:24'),(3,2,'Il ventaglio - Goldoni','\\static\\imgs\\eventi\\il ventaglio goldoni.png',NULL,'2025-09-22 10:24:24'),(4,4,'Pool Brunch Party','\\static\\imgs\\eventi\\pool brunch party.png','Party esclusivo in piscina con brunch gourmet e intrattenimento','2025-09-22 10:24:24');
/*!40000 ALTER TABLE `eventi` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `locali`
--

DROP TABLE IF EXISTS `locali`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `locali` (
  `id` int NOT NULL AUTO_INCREMENT,
  `nome_locale` varchar(100) NOT NULL,
  `luogo` varchar(100) NOT NULL,
  `posti` int NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `locali`
--

LOCK TABLES `locali` WRITE;
/*!40000 ALTER TABLE `locali` DISABLE KEYS */;
INSERT INTO `locali` VALUES (1,'Music Lounge','Ponte3-Piano2',150,'2025-09-22 10:24:20'),(2,'Teatro','Ponte8-Piano3',350,'2025-09-22 10:24:20'),(3,'Casino\'','Ponte7-Piano4',450,'2025-09-22 10:24:20'),(4,'Piscina','Ponte5-Piano9',150,'2025-09-22 10:24:20');
/*!40000 ALTER TABLE `locali` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `prenotazioni`
--

DROP TABLE IF EXISTS `prenotazioni`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `prenotazioni` (
  `id` int NOT NULL AUTO_INCREMENT,
  `utente_id` int NOT NULL,
  `replica_id` int NOT NULL,
  `quantita` int NOT NULL,
  `stato` varchar(20) DEFAULT 'confermata',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `utente_id` (`utente_id`),
  KEY `replica_id` (`replica_id`),
  CONSTRAINT `prenotazioni_ibfk_1` FOREIGN KEY (`utente_id`) REFERENCES `utenti` (`id`) ON DELETE CASCADE,
  CONSTRAINT `prenotazioni_ibfk_2` FOREIGN KEY (`replica_id`) REFERENCES `repliche` (`id`) ON DELETE CASCADE,
  CONSTRAINT `prenotazioni_chk_1` CHECK ((`quantita` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `prenotazioni`
--

LOCK TABLES `prenotazioni` WRITE;
/*!40000 ALTER TABLE `prenotazioni` DISABLE KEYS */;
INSERT INTO `prenotazioni` VALUES (1,1,4,2,'confermata','2025-09-22 10:24:33'),(2,2,2,5,'confermata','2025-09-22 10:24:33'),(3,1,2,2,'confermata','2025-09-22 10:24:33'),(4,4,4,2,'confermata','2025-09-22 10:24:33'),(5,4,1,1,'confermata','2025-09-22 10:48:07');
/*!40000 ALTER TABLE `prenotazioni` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `repliche`
--

DROP TABLE IF EXISTS `repliche`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `repliche` (
  `id` int NOT NULL AUTO_INCREMENT,
  `evento_id` int NOT NULL,
  `data_ora` datetime NOT NULL,
  `annullato` tinyint(1) DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `evento_id` (`evento_id`),
  CONSTRAINT `repliche_ibfk_1` FOREIGN KEY (`evento_id`) REFERENCES `eventi` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `repliche`
--

LOCK TABLES `repliche` WRITE;
/*!40000 ALTER TABLE `repliche` DISABLE KEYS */;
INSERT INTO `repliche` VALUES (1,1,'2024-07-27 20:30:00',0,'2025-09-22 10:24:28'),(2,1,'2024-07-28 20:30:00',0,'2025-09-22 10:24:28'),(3,1,'2024-07-29 20:30:00',0,'2025-09-22 10:24:28'),(4,2,'2024-08-01 20:30:00',0,'2025-09-22 10:24:28'),(5,3,'2024-07-30 21:00:00',0,'2025-09-22 10:24:28'),(6,4,'2024-07-27 21:00:00',1,'2025-09-22 10:24:28');
/*!40000 ALTER TABLE `repliche` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `utenti`
--

DROP TABLE IF EXISTS `utenti`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `utenti` (
  `id` int NOT NULL AUTO_INCREMENT,
  `cognome` varchar(100) NOT NULL,
  `nome` varchar(100) NOT NULL,
  `telefono` varchar(20) NOT NULL,
  `email` varchar(150) NOT NULL,
  `password` varchar(255) NOT NULL,
  `ruolo` varchar(20) DEFAULT 'passeggero',
  `attivo` tinyint(1) DEFAULT '1',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `utenti`
--

LOCK TABLES `utenti` WRITE;
/*!40000 ALTER TABLE `utenti` DISABLE KEYS */;
INSERT INTO `utenti` VALUES (1,'Cassini','Antonio','3351122333','casi.anto@mail.com','Cassini77!','passeggero',1,'2025-09-22 10:23:11'),(2,'Benedetti','Bianca','3384455666','b.bianca@usrmail.it','benBianca44_','passeggero',1,'2025-09-22 10:23:11'),(3,'Siciliano','Elena','3389988555','sic89@tel.com','sicEl55!','passeggero',1,'2025-09-22 10:23:11'),(4,'Fornari','Enrico','3335566223','for.enrico@mail.com','Enrico99.','passeggero',1,'2025-09-22 10:23:11'),(5,'Rossi','Marco','3331234567','m.rossi@nave.com','Staff123!','personale',1,'2025-09-22 11:09:16'),(6,'Verdi','Laura','3339876543','l.verdi@nave.com','Admin456!','personale',1,'2025-09-22 11:09:16');
/*!40000 ALTER TABLE `utenti` ENABLE KEYS */;
UNLOCK TABLES;
