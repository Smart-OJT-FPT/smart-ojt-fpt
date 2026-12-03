using SmartOjt.BLL.Common;
using SmartOjt.BLL.Contracts;

namespace SmartOjt.BLL.Interfaces;

public interface IMockInterviewService
{
    Task<List<MockInterviewSessionSummaryDto>> GetMySessionsAsync(CurrentUserContext user, CancellationToken ct = default);
    Task<MockInterviewSessionDetailDto> GetSessionDetailAsync(CurrentUserContext user, long sessionId, CancellationToken ct = default);
    Task<StartMockInterviewResultDto> StartSessionAsync(CurrentUserContext user, StartMockInterviewRequest request, CancellationToken ct = default);
    Task<MockInterviewTurnResultDto> SubmitTurnAsync(CurrentUserContext user, long sessionId, byte[] audioBytes, string fileName, string contentType, CancellationToken ct = default);
    Task<MockEvaluationReportDto> CompleteSessionAsync(CurrentUserContext user, long sessionId, CancellationToken ct = default);
}
