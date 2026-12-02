-- =============================================================================
-- SmartOJT - Database Creation Script (Database-First, SQL Server)
-- Nguồn trích dẫn:
--   - docs/05. Architecture and Deployment.docx (§7: Database=SmartOjt)
--   - docs/06. Logical Data Model Specification.docx (Release 1.0, 28 bảng, 273 cột)
-- =============================================================================

SET NOCOUNT ON;
GO

IF DB_ID(N'SmartOjt') IS NULL
BEGIN
    CREATE DATABASE [SmartOjt]
    COLLATE Vietnamese_CI_AS;
END
GO

USE [SmartOjt];
GO
