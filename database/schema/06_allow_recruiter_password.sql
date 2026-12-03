-- Allow recruiter accounts to use the existing password credential fields.
SET XACT_ABORT ON;
BEGIN TRANSACTION;
IF OBJECT_ID(N'dbo.Account', N'U') IS NULL
    THROW 50001, 'Account table not found. Run the schema migrations first.', 1;
IF EXISTS (SELECT 1 FROM sys.check_constraints WHERE parent_object_id = OBJECT_ID(N'dbo.Account') AND name = N'CK_Account_Credential')
    ALTER TABLE dbo.Account DROP CONSTRAINT CK_Account_Credential;
ALTER TABLE dbo.Account WITH CHECK ADD CONSTRAINT CK_Account_Credential CHECK (
    (Login_Provider = 'GOOGLE' AND Password_Hash IS NULL AND Feid_Username IS NULL)
    OR (Login_Provider = 'FEID' AND Password_Hash IS NOT NULL AND Feid_Username IS NOT NULL AND Account_Role IN ('STUDENT', 'RECRUITER'))
);
COMMIT TRANSACTION;
