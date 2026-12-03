namespace SmartOjt.API.Auth;

/// <summary>
/// Vai trò và Policy phân quyền khớp Account.Account_Role (docs/06 §3.1 &amp; docs/07 §2.5).
/// </summary>
public static class RolePolicies
{
    public const string Student = "STUDENT";
    public const string Recruiter = "RECRUITER";
    public const string Admin = "ADMIN";

    public const string StudentOrRecruiter = "STUDENT_OR_RECRUITER";
    public const string StudentOrAdmin = "STUDENT_OR_ADMIN";
    public const string AuthenticatedAll = "AUTHENTICATED_ALL";
}
