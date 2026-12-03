namespace SmartOjt.BLL.Common;

/// <summary>
/// Vỏ bọc phản hồi thành công đồng nhất: {statusCode, message, data}.
/// Nguồn: docs/07. API Specification.docx §2.1 & docs/08. OpenAPI Specification.yaml (ApiResponse).
/// </summary>
public sealed record ApiResponse<T>(int StatusCode, string Message, T? Data)
{
    public static ApiResponse<T> Ok(T? data, string message = "Thao tác thực hiện thành công.")
        => new(200, message, data);

    public static ApiResponse<T> Created(T? data, string message = "Tạo mới thành công.")
        => new(201, message, data);
}

/// <summary>
/// Vỏ bọc phân trang chuẩn: data = {items, page, pageSize, totalItems, totalPages}.
/// Nguồn: docs/07. API Specification.docx §2.3.
/// </summary>
public sealed record PagedResult<T>(
    IReadOnlyList<T> Items,
    int Page,
    int PageSize,
    int TotalItems,
    int TotalPages);

public sealed record ErrorDetail(string? Field, string Message);

/// <summary>
/// Vỏ bọc phản hồi lỗi đồng nhất: {statusCode, errorCode, message, details[], correlationId}.
/// Nguồn: docs/07. API Specification.docx §2.1 & docs/08. OpenAPI Specification.yaml.
/// </summary>
public sealed record ErrorResponse(
    int StatusCode,
    string ErrorCode,
    string Message,
    IReadOnlyList<ErrorDetail> Details,
    string CorrelationId);
