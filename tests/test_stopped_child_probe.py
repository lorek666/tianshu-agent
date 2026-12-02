from queue import Queue

from support import engine_for
from test_g2_delegation_control import _call
from test_g2_delegation_exec import _events, _spawn_then_park, _stack, _workspace

from tianshu.control import ControlPlane
from tianshu.model import ModelResponse, ScriptedModel
from tianshu.worker import Worker


def test_real_child_pause_and_resume(tmp_path):
    workspace = _workspace(tmp_path)
    log, stack = _stack(tmp_path)
    try:
        task = stack.tasks.create_task("父任务", [str(workspace)], max_subtasks=2)
        _, parent = _spawn_then_park(stack, task)
        (child,) = stack.tasks.list_subtasks(parent.run_id)
        resume_requests = Queue()
        plane = ControlPlane(stack, model=ScriptedModel([]), resume_requests=resume_requests)

        class PauseDuringModel(ScriptedModel):
            def complete(self, messages, tools):
                response = plane.handle("run.pause", {"run_id": child.child_run_id})["run"]
                assert response["state"] == "running"
                assert response["control_requested"] == "pause"
                return super().complete(messages, tools)

        model = PauseDuringModel([ModelResponse("end_turn", content="子任务答复")])
        with Worker(stack, model=model, heartbeat_interval_ms=None) as worker:
            assert worker.drain(max_jobs=1) == [child.child_run_id]
            assert worker.errors == []
            assert worker.drain(max_jobs=1) == []
        paused = plane.handle("run.status", {"run_id": child.child_run_id})["run"]
        assert paused["state"] == "paused"
        parked = stack.claims.get(child.job_id)
        assert parked.state == "waiting"
        assert stack.tasks.get_subtask(parent.run_id, child.subtask_id).state == "running"
        assert stack.tasks.count_unfinished_subtasks(parent.run_id) == 1
        assert stack.claims.job_for_run(parent.run_id).state == "waiting"
        assert _events(log, parent.run_id, "subtask.finished") == []
        parent_claim = stack.claims.claim(stack.claims.job_for_run(parent.run_id).job_id)
        parent_run = stack.tasks.get_run(parent.run_id)
        _, status = _call(stack, task, parent_run, parent_claim, "subtask.status", child.subtask_id)
        _, result = _call(stack, task, parent_run, parent_claim, "subtask.result", child.subtask_id)
        assert status.output["state"] == "running"
        assert status.output["child_run_state"] == "paused"
        assert result.output == {"subtask_id": child.subtask_id, "state": "running", "done": False}
        stack.claims.park(parent_claim, reason="waiting_children")

        enqueued = plane.handle("run.resume", {"run_id": child.child_run_id})["run"]
        assert enqueued["state"] == "paused"
        assert resume_requests.get_nowait() == child.child_run_id
        plane.resume_drained(child.child_run_id)
        no_more_calls = ScriptedModel([])
        resumed = engine_for(stack, no_more_calls).resume_run(child.child_run_id)
        assert resumed.state == "succeeded"
        assert no_more_calls.calls == 0
        finished = stack.claims.get(child.job_id)
        assert finished.state == "done"
        assert finished.claim_epoch == parked.claim_epoch + 1
        assert stack.claims.job_for_run(parent.run_id).state == "pending"
        assert len(_events(log, parent.run_id, "subtask.spawned")) == 1
        assert len(_events(log, parent.run_id, "subtask.finished")) == 1
    finally:
        log.close()
