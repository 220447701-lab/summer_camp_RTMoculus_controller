using UnityEngine;

public class TestController : MonoBehaviour
{
    void Update()
    {
        // 左右両方のコントローラで処理す
        CheckController(OVRInput.Controller.RTouch, "Right");
    }

    void CheckController(OVRInput.Controller controller, string hand)
    {
        // 位置・回転・角速度
        Vector3 pos = OVRInput.GetLocalControllerPosition(controller);
        Quaternion rot = OVRInput.GetLocalControllerRotation(controller);
        //Vector3 angVel = OVRInput.GetLocalControllerAngularVelocity(controller);

        // グリッパーに相当するトリガー値（0.0～1.0）
        //float indexTrigger = OVRInput.Get(OVRInput.Axis1D.PrimaryIndexTrigger, controller);
        float handTrigger  = OVRInput.Get(OVRInput.Axis1D.PrimaryHandTrigger);

        // デバッグ表示
        Debug.Log(
            $"Right Pos:{pos}, Rot:{rot.eulerAngles}, HandTrigger:{handTrigger}"
        );

        // ボタンの状態（A/B は右手、X/Y は左手）
        //bool buttonOne = OVRInput.Get(OVRInput.Button.One, controller);
        //bool buttonTwo = OVRInput.Get(OVRInput.Button.Two, controller);

        //bool buttonOnePressed = OVRInput.GetDown(OVRInput.Button.One, controller);
       // bool buttonTwoPressed = OVRInput.GetDown(OVRInput.Button.Two, controller);

        //if (buttonOne || buttonTwo)
        //{
            //Debug.Log($"{hand} ButtonOne:{buttonOne} (Pressed:{buttonOnePressed}), ButtonTwo:{buttonTwo} (Pressed:{buttonTwoPressed})");
        //}
    }
}
