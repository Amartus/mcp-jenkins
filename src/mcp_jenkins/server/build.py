import os
import re
from typing import Literal

from fastmcp import Context

from mcp_jenkins.core.lifespan import jenkins
from mcp_jenkins.server import mcp


@mcp.tool(tags=['read'])
async def get_running_builds(ctx: Context) -> list[dict]:
    """Get all running builds from Jenkins

    Returns:
        A list of all running builds
    """
    return [
        item.model_dump(include={'number', 'url', 'building', 'timestamp'})
        for item in jenkins(ctx).get_running_builds()
    ]


@mcp.tool(tags=['read'])
async def get_build(ctx: Context, fullname: str, number: int | None = None) -> dict:
    """Get specific build info from Jenkins

    Args:
        fullname: The fullname of the job
        number: The number of the build, if None, get the last build

    Returns:
        The build info
    """
    if number is None:
        number = jenkins(ctx).get_item(fullname=fullname, depth=1).lastBuild.number

    return jenkins(ctx).get_build(fullname=fullname, number=number).model_dump(exclude_none=True)


@mcp.tool(tags=['read'])
async def get_build_scripts(ctx: Context, fullname: str, number: int | None = None) -> list[str]:
    """Get the scripts used in a specific build in Jenkins

    Args:
        fullname: The fullname of the job
        number: The number of the build, if None, get the last build

    Returns:
        A list of scripts used in the build
    """
    if number is None:
        number = jenkins(ctx).get_item(fullname=fullname, depth=1).lastBuild.number

    return jenkins(ctx).get_build_replay(fullname=fullname, number=number).scripts


@mcp.tool(tags=['read'])
async def get_build_console_output(ctx: Context, fullname: str, number: int | None = None) -> str:
    """Get the console output of a specific build in Jenkins

    Args:
        fullname: The fullname of the job
        number: The number of the build, if None, get the last build

    Returns:
        The console output of the build
    """
    if number is None:
        number = jenkins(ctx).get_item(fullname=fullname, depth=1).lastBuild.number

    return jenkins(ctx).get_build_console_output(fullname=fullname, number=number)


@mcp.tool(tags=['read'])
async def get_build_logs(
    ctx: Context,
    fullname: str,
    number: int | None = None,
    pattern: str | None = None,
    limit: int = 1000,
    seq: Literal['asc', 'desc'] = 'asc',
) -> str:
    """Get filtered build logs from Jenkins with pattern matching, line limiting, and ordering

    This is an enhanced version of get_build_console_output that supports filtering
    log lines by regex pattern, limiting the number of returned lines, and controlling
    the order of results.

    Args:
        fullname: The fullname of the job
        number: The number of the build, if None, get the last build
        pattern: A regex pattern to filter log lines (only matching lines are returned)
        limit: The maximum number of lines to return (default: 1000)
        seq: Order of log lines - 'asc' for oldest first, 'desc' for newest first

    Returns:
        The filtered build logs as a string
    """
    if number is None:
        number = jenkins(ctx).get_item(fullname=fullname, depth=1).lastBuild.number

    output = jenkins(ctx).get_build_console_output(fullname=fullname, number=number)

    result = []
    lines = output.split('\n')
    for line in lines if seq == 'asc' else reversed(lines):
        if pattern is None or re.search(pattern, line):
            result.append(line)
        if len(result) >= limit:
            break

    return '\n'.join(result if seq == 'asc' else list(reversed(result)))


@mcp.tool(tags=['read'])
async def get_build_test_report(ctx: Context, fullname: str, number: int | None = None) -> dict:
    """Get the test report of a specific build in Jenkins

    Args:
        fullname: The fullname of the job
        number: The number of the build, if None, get the last build

    Returns:
        The test report of the build
    """
    if number is None:
        number = jenkins(ctx).get_item(fullname=fullname, depth=1).lastBuild.number

    return jenkins(ctx).get_build_test_report(fullname=fullname, number=number)


@mcp.tool(tags=['write'])
async def stop_build(ctx: Context, fullname: str, number: int) -> None:
    """Stop a specific build in Jenkins

    Args:
        fullname: The fullname of the job
        number: The number of the build to stop
    """
    return jenkins(ctx).stop_build(fullname=fullname, number=number)


@mcp.tool(tags=['write'])
async def save_build_artifact(
    ctx: Context,
    fullname: str,
    number: int,
    artifact_path: str,
    save_path: str,
) -> str:
    """Download a build artifact from Jenkins and save it to disk

    Args:
        fullname: The fullname of the job
        number: The number of the build
        artifact_path: The relative path of the artifact in Jenkins (e.g., 'report.zip')
        save_path: The full local path where to save the file (e.g., '/tmp/report.zip')

    Returns:
        The absolute path where the file was saved
    """
    artifact_bytes = jenkins(ctx).get_build_artifact(fullname=fullname, number=number, artifact=artifact_path)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    with open(save_path, 'wb') as f:
        f.write(artifact_bytes)

    return os.path.abspath(save_path)
