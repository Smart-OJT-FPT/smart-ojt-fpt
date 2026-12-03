namespace SmartOjt.BLL.Common;

public sealed record CurrentUserContext(
    int AccountId,
    string Role,
    int? OrganizationId,
    string? ClientIp);
