CREATE DATABASE  IF NOT EXISTS `escapegame` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `escapegame`;
-- MySQL dump 10.13  Distrib 8.0.40, for Win64 (x86_64)
--
-- Host: localhost    Database: escapegame
-- ------------------------------------------------------
-- Server version	8.0.40

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `devices`
--

DROP TABLE IF EXISTS `devices`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `devices` (
  `deviceID` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  `macadres` varchar(45) COLLATE utf8mb4_general_ci NOT NULL,
  `img` varchar(45) COLLATE utf8mb4_general_ci NOT NULL,
  PRIMARY KEY (`deviceID`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `devices`
--

LOCK TABLES `devices` WRITE;
/*!40000 ALTER TABLE `devices` DISABLE KEYS */;
INSERT INTO `devices` VALUES (17,'rood','A0:9E:1A:91:18:E4','images/Scientist_rood.png'),(18,'groen','A0:9E:1A:91:18:DB','images/Scientist_groen.png'),(19,'blauw','A0:9E:1A:91:18:72','images/Scientist_blauw.png'),(20,'geel','A0:9E:1A:91:18:91','images/Scientist_geel.png'),(21,'paars','A0:9E:1A:91:18:BC','images/Scientist_paars.png');
/*!40000 ALTER TABLE `devices` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `devicespersession`
--

DROP TABLE IF EXISTS `devicespersession`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `devicespersession` (
  `DevicesPerSessionID` int NOT NULL AUTO_INCREMENT,
  `sessionID` int NOT NULL,
  `deviceID` int NOT NULL,
  `deviceValue` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  PRIMARY KEY (`DevicesPerSessionID`),
  KEY `sessionID` (`sessionID`),
  KEY `deviceID` (`deviceID`),
  CONSTRAINT `devicespersession_ibfk_1` FOREIGN KEY (`sessionID`) REFERENCES `sessions` (`sessionID`),
  CONSTRAINT `devicespersession_ibfk_2` FOREIGN KEY (`deviceID`) REFERENCES `devices` (`deviceID`)
) ENGINE=InnoDB AUTO_INCREMENT=117 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `devicespersession`
--

LOCK TABLES `devicespersession` WRITE;
/*!40000 ALTER TABLE `devicespersession` DISABLE KEYS */;
INSERT INTO `devicespersession` VALUES (3,425,17,'0'),(4,425,20,'0'),(5,426,17,'0'),(6,426,20,'0'),(7,427,20,'0'),(8,427,17,'0'),(9,428,17,'0'),(10,428,20,'0'),(11,429,20,'0'),(12,429,17,'0'),(13,430,17,'0'),(14,430,20,'0'),(15,431,17,'0'),(16,431,20,'0'),(17,432,17,'0'),(18,432,20,'0'),(19,433,20,'0'),(20,433,17,'0'),(21,434,17,'0'),(22,434,20,'0'),(23,435,17,'0'),(24,435,20,'0'),(25,436,17,'0'),(26,436,20,'0'),(27,437,17,'0'),(28,437,20,'0'),(29,438,17,'0'),(30,438,20,'0'),(31,439,17,'0'),(32,439,20,'0'),(33,440,20,'0'),(34,440,17,'0'),(35,441,17,'0'),(36,441,20,'0'),(37,442,17,'0'),(38,442,20,'0'),(39,443,17,'0'),(40,443,20,'0'),(41,444,17,'0'),(42,444,20,'0'),(43,445,20,'0'),(44,445,17,'0'),(45,446,20,'0'),(46,446,17,'0'),(47,447,20,'0'),(48,447,17,'0'),(49,448,17,'0'),(50,448,20,'0'),(51,449,20,'0'),(52,449,17,'0'),(53,450,20,'0'),(54,450,17,'0'),(55,451,17,'0'),(56,451,20,'0'),(57,452,17,'0'),(58,452,20,'0'),(59,453,17,'0'),(60,453,20,'0'),(61,454,20,'0'),(62,454,17,'0'),(63,455,17,'0'),(64,455,20,'0'),(65,456,20,'0'),(66,456,17,'0'),(67,457,20,'0'),(68,457,17,'0'),(69,458,20,'0'),(70,458,17,'0'),(71,459,17,'0'),(72,459,20,'0'),(73,460,17,'0'),(74,460,20,'0'),(75,461,17,'0'),(76,461,20,'0'),(77,462,21,'0'),(78,462,18,'0'),(79,463,18,'0'),(80,463,21,'0'),(81,464,18,'0'),(82,464,21,'0'),(83,465,18,'0'),(84,465,21,'0'),(85,466,21,'0'),(86,466,18,'0'),(87,467,21,'0'),(88,467,18,'0'),(89,468,18,'0'),(90,468,21,'0'),(91,469,17,'0'),(92,469,20,'0'),(93,470,18,'0'),(94,470,21,'0'),(95,471,18,'0'),(96,471,21,'0'),(97,472,18,'0'),(98,472,21,'0'),(99,473,18,'0'),(100,473,21,'0'),(101,474,18,'0'),(102,474,21,'0'),(103,475,18,'0'),(104,475,20,'0'),(105,475,21,'0'),(106,475,17,'0'),(107,476,18,'0'),(108,476,20,'0'),(109,476,21,'0'),(110,476,17,'0'),(111,477,20,'0'),(112,477,21,'0'),(113,478,20,'0'),(114,478,21,'0'),(115,479,20,'0'),(116,479,21,'0');
/*!40000 ALTER TABLE `devicespersession` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `games`
--

DROP TABLE IF EXISTS `games`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `games` (
  `gameID` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  PRIMARY KEY (`gameID`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `games`
--

LOCK TABLES `games` WRITE;
/*!40000 ALTER TABLE `games` DISABLE KEYS */;
INSERT INTO `games` VALUES (1,'Hartslag Drempel'),(2,'Morsecode'),(3,'Team Synchronisatie'),(4,'Doolhof'),(5,'Memory game'),(6,'Hartslag Uithouding'),(7,'Gummybears'),(8,'Puzzel'),(9,'Gemiddelde hartslag'),(10,'Rust'),(11,'Hint');
/*!40000 ALTER TABLE `games` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `gamespersession`
--

DROP TABLE IF EXISTS `gamespersession`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `gamespersession` (
  `gamePerSessionID` int NOT NULL AUTO_INCREMENT,
  `sessionID` int NOT NULL,
  `gameID` int NOT NULL,
  `score` int NOT NULL,
  PRIMARY KEY (`gamePerSessionID`),
  KEY `sessionID` (`sessionID`),
  KEY `gameID` (`gameID`),
  CONSTRAINT `gamespersession_ibfk_1` FOREIGN KEY (`sessionID`) REFERENCES `sessions` (`sessionID`),
  CONSTRAINT `gamespersession_ibfk_2` FOREIGN KEY (`gameID`) REFERENCES `games` (`gameID`)
) ENGINE=InnoDB AUTO_INCREMENT=360 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `gamespersession`
--

LOCK TABLES `gamespersession` WRITE;
/*!40000 ALTER TABLE `gamespersession` DISABLE KEYS */;
INSERT INTO `gamespersession` VALUES (125,425,1,50),(127,425,2,250),(128,425,3,80),(129,425,11,-100),(130,425,4,90),(131,425,5,25),(132,425,6,100),(133,425,7,150),(134,425,8,-50),(135,425,9,100),(136,425,10,60),(137,426,1,100),(138,426,2,250),(139,426,3,90),(140,426,11,-100),(141,426,4,70),(142,426,5,25),(143,426,6,90),(144,426,7,150),(145,426,8,0),(146,426,9,100),(147,426,10,80),(148,427,1,100),(149,427,1,100),(150,427,3,100),(151,427,1,100),(152,427,1,100),(153,427,1,100),(154,427,2,250),(155,427,4,100),(156,427,2,250),(157,427,3,100),(158,427,4,100),(159,427,1,100),(160,427,2,250),(161,427,4,100),(162,427,2,250),(163,427,2,250),(168,431,2,250),(169,431,4,100),(170,431,5,25),(171,427,1,30),(172,431,7,150),(173,431,8,0),(174,433,4,100),(175,433,2,250),(176,433,8,-30),(177,433,8,0),(178,433,4,100),(179,433,3,100),(180,433,8,0),(181,433,2,250),(182,433,2,250),(183,433,8,0),(184,433,4,100),(185,433,7,140),(186,433,9,100),(187,433,4,100),(188,433,2,250),(189,433,4,100),(190,433,2,250),(191,433,3,100),(192,433,8,0),(193,433,10,0),(194,434,1,100),(195,434,1,100),(196,434,10,100),(197,434,1,100),(198,434,1,0),(199,434,1,100),(200,434,1,100),(201,435,1,100),(202,435,6,50),(203,435,5,25),(204,436,1,100),(205,436,2,240),(206,436,9,100),(207,436,5,25),(208,436,7,150),(209,436,6,110),(210,436,3,100),(211,436,8,0),(213,436,4,90),(214,436,10,100),(215,436,1,100),(216,436,4,100),(217,436,6,100),(218,436,8,0),(219,436,5,25),(220,436,3,100),(221,436,9,100),(222,436,2,250),(223,436,7,150),(224,436,10,100),(240,437,1,70),(241,437,2,50),(242,437,3,100),(243,437,4,50),(244,437,5,50),(245,437,6,50),(246,437,7,50),(247,437,8,-10),(248,437,9,50),(249,437,10,50),(255,452,1,100),(256,452,7,150),(257,452,2,250),(258,452,9,100),(259,452,8,0),(260,452,3,100),(261,452,5,25),(262,452,6,90),(263,452,4,100),(264,452,10,90),(265,452,1,100),(266,452,1,90),(267,452,5,25),(268,452,3,90),(269,452,4,80),(270,452,6,110),(271,452,9,100),(272,452,2,250),(273,452,8,0),(274,452,7,150),(275,452,10,80),(276,463,3,100),(277,463,9,100),(278,463,10,100),(279,463,10,100),(280,467,1,100),(281,466,1,0),(282,467,6,100),(283,468,1,100),(284,470,1,100),(285,470,6,90),(286,470,5,25),(287,470,8,0),(288,470,1,100),(289,471,1,100),(290,471,2,250),(291,472,1,100),(292,472,9,100),(293,472,3,90),(294,472,6,110),(295,472,4,100),(296,472,5,50),(297,472,7,150),(298,472,2,250),(300,472,8,0),(301,468,1,100),(302,472,5,50),(303,473,1,100),(319,468,1,100),(320,468,3,80),(322,472,10,0),(323,468,1,100),(324,468,1,100),(325,468,3,100),(326,474,1,100),(327,474,3,100),(328,474,1,100),(329,468,1,100),(330,474,1,100),(331,468,1,100),(332,468,1,100),(333,474,1,100),(334,468,1,100),(335,474,1,100),(336,466,3,100),(337,466,9,0),(338,466,3,100),(339,468,1,80),(340,474,1,80),(341,466,3,100),(342,466,9,0),(343,466,10,0),(344,474,1,100),(345,468,1,100),(346,474,1,80),(347,468,1,80),(348,474,1,100),(349,468,1,100),(350,478,1,100),(351,478,8,0),(352,478,3,90),(353,478,6,90),(354,478,2,170),(355,478,5,25),(356,478,7,150),(357,478,9,100),(358,478,4,100),(359,478,10,80);
/*!40000 ALTER TABLE `gamespersession` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sessions`
--

DROP TABLE IF EXISTS `sessions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sessions` (
  `sessionID` int NOT NULL AUTO_INCREMENT,
  `groepName` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  `moeilijkheid` varchar(45) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `starttijd` datetime DEFAULT NULL,
  `eindtijd` datetime DEFAULT NULL,
  PRIMARY KEY (`sessionID`)
) ENGINE=InnoDB AUTO_INCREMENT=480 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sessions`
--

LOCK TABLES `sessions` WRITE;
/*!40000 ALTER TABLE `sessions` DISABLE KEYS */;
INSERT INTO `sessions` VALUES (425,'Team_project','1','2025-01-27 19:52:26','2025-01-27 19:58:08'),(426,'tester1234','1','2025-01-27 19:58:48','2025-01-27 20:07:25'),(427,'45','1','2025-01-27 20:29:12',NULL),(428,'zaza','1',NULL,NULL),(429,'zazaza','1',NULL,NULL),(430,'za','1',NULL,NULL),(431,'Arthur','1','2025-01-27 20:31:35',NULL),(432,'Arthurs','2','2025-01-27 22:13:23',NULL),(433,'az','2','2025-01-28 00:42:36','2025-01-27 22:35:25'),(434,'tester123','1','2025-01-27 23:12:49','2025-01-27 22:54:24'),(435,'Nice To Haves','1','2025-01-27 23:19:13',NULL),(436,'Nice To Haves','1','2025-01-28 00:58:45','2025-01-28 00:59:34'),(437,'Testers1','1','2025-01-28 00:11:47',NULL),(438,'aezzazazazaeza','1','2025-01-27 23:56:25',NULL),(439,'zaeaez','1','2025-01-28 00:00:07',NULL),(440,'zaza','1','2025-01-28 00:00:36',NULL),(441,'aeaz','1','2025-01-28 00:16:51',NULL),(442,'zaza','1','2025-01-28 00:21:22',NULL),(443,'eazeza','1','2025-01-28 00:43:05',NULL),(444,'za','1','2025-01-28 00:50:27','2025-01-28 00:49:28'),(445,'azza','1','2025-01-28 00:58:28',NULL),(446,'eazeza','1',NULL,NULL),(447,'eza','1',NULL,NULL),(448,'zaza','1','2025-01-28 10:39:47','2025-01-28 10:22:30'),(449,'456','1','2025-01-28 10:37:32',NULL),(450,'eaz','1','2025-01-28 10:54:58',NULL),(451,'4565','1','2025-01-28 11:06:37','2025-01-28 11:03:26'),(452,'Finale','1','2025-01-28 11:30:11','2025-01-28 11:27:55'),(453,'645','1','2025-01-28 11:18:46',NULL),(454,'plopKoek','1','2025-01-28 11:20:17',NULL),(455,'864dq5','1','2025-01-28 12:08:22','2025-01-28 11:46:27'),(456,'zeaeaz','1',NULL,NULL),(457,'zeaazeeaz','1',NULL,NULL),(458,'ezaeza','1',NULL,NULL),(459,'eaz','1',NULL,NULL),(460,'eazaezr65','1','2025-01-28 12:14:23',NULL),(461,'eazeza','1',NULL,NULL),(462,'qdsdsq','1','2025-01-28 12:25:41',NULL),(463,'Testing','1','2025-01-28 12:37:20','2025-01-28 12:28:45'),(464,'ldjhfb','1','2025-01-28 12:43:49',NULL),(465,'ldjhfbdsgv','1','2025-01-28 12:44:59',NULL),(466,'frsv','1','2025-01-28 14:43:50','2025-01-28 14:44:27'),(467,'trolls','1','2025-01-28 12:47:51',NULL),(468,'trolls','1','2025-01-28 15:27:04',NULL),(469,'Trolls','1',NULL,NULL),(470,'Trolls','1','2025-01-28 12:56:47',NULL),(471,'kdlfughj','1','2025-01-28 12:57:28',NULL),(472,'Testing123','1','2025-01-28 13:36:36','2025-01-28 13:41:28'),(473,'azza','1','2025-01-28 13:24:39',NULL),(474,'ezaez','1','2025-01-28 15:27:04',NULL),(475,'WhereFree','1','2025-01-28 15:44:50',NULL),(476,'GameOn','1','2025-01-28 15:52:02',NULL),(477,'HoWeStErS','1','2025-01-28 15:54:42',NULL),(478,'HoWeStErS','1','2025-01-28 15:55:45','2025-01-28 16:05:00'),(479,'tester1234ez','1','2025-01-28 16:08:03',NULL);
/*!40000 ALTER TABLE `sessions` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-01-28 16:14:34
