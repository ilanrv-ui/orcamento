-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: orcamento_db
-- ------------------------------------------------------
-- Server version	8.0.43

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
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
INSERT INTO `auth_group` VALUES (1,'Admin'),(3,'gestor_orcamento'),(4,'operacional'),(2,'Operator');
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',2,'add_permission'),(6,'Can change permission',2,'change_permission'),(7,'Can delete permission',2,'delete_permission'),(8,'Can view permission',2,'view_permission'),(9,'Can add group',3,'add_group'),(10,'Can change group',3,'change_group'),(11,'Can delete group',3,'delete_group'),(12,'Can view group',3,'view_group'),(13,'Can add user',4,'add_user'),(14,'Can change user',4,'change_user'),(15,'Can delete user',4,'delete_user'),(16,'Can view user',4,'view_user'),(17,'Can add content type',5,'add_contenttype'),(18,'Can change content type',5,'change_contenttype'),(19,'Can delete content type',5,'delete_contenttype'),(20,'Can view content type',5,'view_contenttype'),(21,'Can add session',6,'add_session'),(22,'Can change session',6,'change_session'),(23,'Can delete session',6,'delete_session'),(24,'Can view session',6,'view_session'),(25,'Can add account',7,'add_account'),(26,'Can change account',7,'change_account'),(27,'Can delete account',7,'delete_account'),(28,'Can view account',7,'view_account'),(29,'Can add cost center',8,'add_costcenter'),(30,'Can change cost center',8,'change_costcenter'),(31,'Can delete cost center',8,'delete_costcenter'),(32,'Can view cost center',8,'view_costcenter'),(33,'Can add imported file',9,'add_importedfile'),(34,'Can change imported file',9,'change_importedfile'),(35,'Can delete imported file',9,'delete_importedfile'),(36,'Can view imported file',9,'view_importedfile'),(37,'Can add user status log',10,'add_userstatuslog'),(38,'Can change user status log',10,'change_userstatuslog'),(39,'Can delete user status log',10,'delete_userstatuslog'),(40,'Can view user status log',10,'view_userstatuslog'),(41,'Can add actual expense',11,'add_actualexpense'),(42,'Can change actual expense',11,'change_actualexpense'),(43,'Can delete actual expense',11,'delete_actualexpense'),(44,'Can view actual expense',11,'view_actualexpense'),(45,'Can add budget version',12,'add_budgetversion'),(46,'Can change budget version',12,'change_budgetversion'),(47,'Can delete budget version',12,'delete_budgetversion'),(48,'Can view budget version',12,'view_budgetversion'),(49,'Can add budget line',13,'add_budgetline'),(50,'Can change budget line',13,'change_budgetline'),(51,'Can delete budget line',13,'delete_budgetline'),(52,'Can view budget line',13,'view_budgetline'),(53,'Can add user profile',14,'add_userprofile'),(54,'Can change user profile',14,'change_userprofile'),(55,'Can delete user profile',14,'delete_userprofile'),(56,'Can view user profile',14,'view_userprofile');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user`
--

DROP TABLE IF EXISTS `auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `first_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `last_name` varchar(150) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(254) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user`
--

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
INSERT INTO `auth_user` VALUES (1,'pbkdf2_sha256$1000000$dSwm22ushBlggaRN8zxImF$/LSXp5fgmHebgRmEz3DNfP5v/bfgCnrVmXImfWgIAzw=','2025-09-20 20:56:22.933482',1,'img','','','ilanrv@gmail.com',1,1,'2025-09-20 15:56:47.336018'),(9,'pbkdf2_sha256$1000000$h0Ou6ySbFM6SQc2wJsBv7N$H4Bnw+8loC4zYg6l7qoZcazWsmlUatP168QNO7aUeJo=','2025-09-20 20:55:16.772669',0,'IlanRV','ILAN','GUIMARAES','ilanrv@gmail.com',0,1,'2025-09-20 20:54:24.690478');
/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_groups`
--

DROP TABLE IF EXISTS `auth_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_groups`
--

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
INSERT INTO `auth_user_groups` VALUES (11,9,3);
/*!40000 ALTER TABLE `auth_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_user_permissions`
--

DROP TABLE IF EXISTS `auth_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_user_permissions`
--

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `budget_budgetline`
--

DROP TABLE IF EXISTS `budget_budgetline`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `budget_budgetline` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `year` int unsigned NOT NULL,
  `month` smallint unsigned NOT NULL,
  `amount` decimal(14,2) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `account_id` bigint NOT NULL,
  `cost_center_id` bigint NOT NULL,
  `version_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_budget_line` (`version_id`,`cost_center_id`,`account_id`,`year`,`month`),
  KEY `budget_budgetline_account_id_6970ddc3_fk_core_account_id` (`account_id`),
  KEY `budget_budgetline_cost_center_id_6fd6277f_fk_core_costcenter_id` (`cost_center_id`),
  CONSTRAINT `budget_budgetline_account_id_6970ddc3_fk_core_account_id` FOREIGN KEY (`account_id`) REFERENCES `core_account` (`id`),
  CONSTRAINT `budget_budgetline_cost_center_id_6fd6277f_fk_core_costcenter_id` FOREIGN KEY (`cost_center_id`) REFERENCES `core_costcenter` (`id`),
  CONSTRAINT `budget_budgetline_version_id_9b2cf7e4_fk_budget_budgetversion_id` FOREIGN KEY (`version_id`) REFERENCES `budget_budgetversion` (`id`),
  CONSTRAINT `budget_budgetline_chk_1` CHECK ((`year` >= 0)),
  CONSTRAINT `budget_budgetline_chk_2` CHECK ((`month` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `budget_budgetline`
--

LOCK TABLES `budget_budgetline` WRITE;
/*!40000 ALTER TABLE `budget_budgetline` DISABLE KEYS */;
/*!40000 ALTER TABLE `budget_budgetline` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `budget_budgetversion`
--

DROP TABLE IF EXISTS `budget_budgetversion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `budget_budgetversion` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `year` int unsigned NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_by_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `budget_budgetversion_name_year_dc1d06b0_uniq` (`name`,`year`),
  KEY `budget_budgetversion_created_by_id_a730c140_fk_auth_user_id` (`created_by_id`),
  CONSTRAINT `budget_budgetversion_created_by_id_a730c140_fk_auth_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `budget_budgetversion_chk_1` CHECK ((`year` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `budget_budgetversion`
--

LOCK TABLES `budget_budgetversion` WRITE;
/*!40000 ALTER TABLE `budget_budgetversion` DISABLE KEYS */;
INSERT INTO `budget_budgetversion` VALUES (1,'PO 2026',2026,'2025-09-20 16:03:59.080681',1,1);
/*!40000 ALTER TABLE `budget_budgetversion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `core_account`
--

DROP TABLE IF EXISTS `core_account`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `core_account` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `code` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `classification` varchar(3) COLLATE utf8mb4_unicode_ci NOT NULL,
  `active` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `core_account`
--

LOCK TABLES `core_account` WRITE;
/*!40000 ALTER TABLE `core_account` DISABLE KEYS */;
INSERT INTO `core_account` VALUES (1,'4001','Sal├írio','exp',1),(2,'4002','Horas Extras','exp',1);
/*!40000 ALTER TABLE `core_account` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `core_actualexpense`
--

DROP TABLE IF EXISTS `core_actualexpense`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `core_actualexpense` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `date` date NOT NULL,
  `amount` decimal(14,2) NOT NULL,
  `memo` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `document_no` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `original_row_hash` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `account_id` bigint NOT NULL,
  `cost_center_id` bigint NOT NULL,
  `source_file_id` bigint NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_expense_per_source_row` (`source_file_id`,`original_row_hash`),
  KEY `core_actualexpense_account_id_2e9f4cdf_fk_core_account_id` (`account_id`),
  KEY `core_actualexpense_cost_center_id_d84f5c66_fk_core_costcenter_id` (`cost_center_id`),
  CONSTRAINT `core_actualexpense_account_id_2e9f4cdf_fk_core_account_id` FOREIGN KEY (`account_id`) REFERENCES `core_account` (`id`),
  CONSTRAINT `core_actualexpense_cost_center_id_d84f5c66_fk_core_costcenter_id` FOREIGN KEY (`cost_center_id`) REFERENCES `core_costcenter` (`id`),
  CONSTRAINT `core_actualexpense_source_file_id_795c9bbd_fk_core_impo` FOREIGN KEY (`source_file_id`) REFERENCES `core_importedfile` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `core_actualexpense`
--

LOCK TABLES `core_actualexpense` WRITE;
/*!40000 ALTER TABLE `core_actualexpense` DISABLE KEYS */;
/*!40000 ALTER TABLE `core_actualexpense` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `core_costcenter`
--

DROP TABLE IF EXISTS `core_costcenter`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `core_costcenter` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `code` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `active` tinyint(1) NOT NULL,
  `parent_id` bigint DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `core_costcenter_parent_id_6daa8a66_fk_core_costcenter_id` (`parent_id`),
  CONSTRAINT `core_costcenter_parent_id_6daa8a66_fk_core_costcenter_id` FOREIGN KEY (`parent_id`) REFERENCES `core_costcenter` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `core_costcenter`
--

LOCK TABLES `core_costcenter` WRITE;
/*!40000 ALTER TABLE `core_costcenter` DISABLE KEYS */;
INSERT INTO `core_costcenter` VALUES (1,'1010','Controladoria',1,NULL),(2,'2020','Logistica Transporte',1,NULL),(3,'1011','Apontamento Produ├º├úo',1,1),(4,'2021','Patio',1,2);
/*!40000 ALTER TABLE `core_costcenter` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `core_importedfile`
--

DROP TABLE IF EXISTS `core_importedfile`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `core_importedfile` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `filename` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `uploaded_at` datetime(6) NOT NULL,
  `rows` int unsigned NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `notes` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `uploaded_by_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `core_importedfile_uploaded_by_id_b79cfc9c_fk_auth_user_id` (`uploaded_by_id`),
  CONSTRAINT `core_importedfile_uploaded_by_id_b79cfc9c_fk_auth_user_id` FOREIGN KEY (`uploaded_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `core_importedfile_chk_1` CHECK ((`rows` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `core_importedfile`
--

LOCK TABLES `core_importedfile` WRITE;
/*!40000 ALTER TABLE `core_importedfile` DISABLE KEYS */;
/*!40000 ALTER TABLE `core_importedfile` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `core_userprofile`
--

DROP TABLE IF EXISTS `core_userprofile`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `core_userprofile` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `must_change_password` tinyint(1) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  CONSTRAINT `core_userprofile_user_id_5141ad90_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `core_userprofile`
--

LOCK TABLES `core_userprofile` WRITE;
/*!40000 ALTER TABLE `core_userprofile` DISABLE KEYS */;
INSERT INTO `core_userprofile` VALUES (1,0,'2025-09-20 17:00:00.481225',1),(9,0,'2025-09-20 20:54:25.660514',9);
/*!40000 ALTER TABLE `core_userprofile` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `core_userstatuslog`
--

DROP TABLE IF EXISTS `core_userstatuslog`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `core_userstatuslog` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `action` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `changed_at` datetime(6) NOT NULL,
  `changed_by_id` int DEFAULT NULL,
  `target_user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `core_userstatuslog_changed_by_id_efbda056_fk_auth_user_id` (`changed_by_id`),
  KEY `core_userstatuslog_target_user_id_7c4d94e2_fk_auth_user_id` (`target_user_id`),
  CONSTRAINT `core_userstatuslog_changed_by_id_efbda056_fk_auth_user_id` FOREIGN KEY (`changed_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `core_userstatuslog_target_user_id_7c4d94e2_fk_auth_user_id` FOREIGN KEY (`target_user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `core_userstatuslog`
--

LOCK TABLES `core_userstatuslog` WRITE;
/*!40000 ALTER TABLE `core_userstatuslog` DISABLE KEYS */;
/*!40000 ALTER TABLE `core_userstatuslog` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext COLLATE utf8mb4_unicode_ci,
  `object_repr` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
INSERT INTO `django_admin_log` VALUES (1,'2025-09-20 20:54:03.001074','8','IlanRV',3,'',4,1);
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `model` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(3,'auth','group'),(2,'auth','permission'),(4,'auth','user'),(13,'budget','budgetline'),(12,'budget','budgetversion'),(5,'contenttypes','contenttype'),(7,'core','account'),(11,'core','actualexpense'),(8,'core','costcenter'),(9,'core','importedfile'),(14,'core','userprofile'),(10,'core','userstatuslog'),(6,'sessions','session');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2025-09-20 15:54:53.430070'),(2,'auth','0001_initial','2025-09-20 15:54:54.446579'),(3,'admin','0001_initial','2025-09-20 15:54:54.677033'),(4,'admin','0002_logentry_remove_auto_add','2025-09-20 15:54:54.686749'),(5,'admin','0003_logentry_add_action_flag_choices','2025-09-20 15:54:54.697791'),(6,'contenttypes','0002_remove_content_type_name','2025-09-20 15:54:54.848994'),(7,'auth','0002_alter_permission_name_max_length','2025-09-20 15:54:54.942884'),(8,'auth','0003_alter_user_email_max_length','2025-09-20 15:54:54.973213'),(9,'auth','0004_alter_user_username_opts','2025-09-20 15:54:54.982384'),(10,'auth','0005_alter_user_last_login_null','2025-09-20 15:54:55.061342'),(11,'auth','0006_require_contenttypes_0002','2025-09-20 15:54:55.065240'),(12,'auth','0007_alter_validators_add_error_messages','2025-09-20 15:54:55.076579'),(13,'auth','0008_alter_user_username_max_length','2025-09-20 15:54:55.176584'),(14,'auth','0009_alter_user_last_name_max_length','2025-09-20 15:54:55.268639'),(15,'auth','0010_alter_group_name_max_length','2025-09-20 15:54:55.293528'),(16,'auth','0011_update_proxy_permissions','2025-09-20 15:54:55.301730'),(17,'auth','0012_alter_user_first_name_max_length','2025-09-20 15:54:55.409426'),(18,'core','0001_initial','2025-09-20 15:54:56.224200'),(19,'budget','0001_initial','2025-09-20 15:54:56.685811'),(20,'sessions','0001_initial','2025-09-20 15:54:56.827955'),(21,'core','0002_userprofile','2025-09-20 17:00:00.554463');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `session_data` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
INSERT INTO `django_session` VALUES ('0je5nypypnb52nqo85lcpq0etd06jrqz','.eJxVjDkOwjAUBe_iGlmx45WSnjNYf3FwANlSnFSIu0OkFNC-mXkvkWBbS9p6XtLM4iyMOP1uCPTIdQd8h3prklpdlxnlrsiDdnltnJ-Xw_07KNDLt554YK0V6KxHbz1lAFYUYg7O-DBEhxMpGl301pDTHllHhR6DJSRronh_AOqkN-I:1v02kF:GSg-IBpZb0Qbk8fbL8HOsrQz4MgrdEABkINTG-aR5RY','2025-10-04 18:55:39.962350'),('exf49py2r1gvi3msop5pcb8kgxgvijli','.eJxVjMsOgjAQRf-la9MUhM7UpXu-oZlHK6gpCYWV8d-VhIVu7znnvkykbR3jVtMSJzUX05nT78Ykj1R2oHcqt9nKXNZlYrsr9qDVDrOm5_Vw_w5GquO37nOTJJCI950iNuAZXIYQiDE5daFlBsyZGV3rz-JSlrZHUEDgviHz_gD5MThN:1v02jv:wuNWFp0cNBhLk2Sq3lSSOiMQCXguxWShaKiwW1NWAu0','2025-10-04 18:55:19.164890'),('r6uj5b2tfrq909rvqvqv6wdh9rsavc1a','.eJxVjMEOwiAQRP-FsyHULbJ69O43kGUXpGogKe3J-O-WpAc9zBzmzcxbeVqX7NcWZz-JuqhBHX6zQPyMpQN5ULlXzbUs8xR0r-idNn2rEl_Xvft3kKnlbR3QskkBkNGioGw2MiQnMHI6BiRx9iynIaJ1QA5CShESmy6CaNTnC_-ZONI:1v04d4:guaGsgWLmUBKJ-PlI3u7BSW_EsA-S3Zm-9njaE7mi_U','2025-10-04 20:56:22.940054');
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-09-20 18:25:13
